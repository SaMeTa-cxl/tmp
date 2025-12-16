"""
Generic LLM invocation node.

Provides a reusable interface for calling OpenAI's chat completions API.
All business logic (prompt construction, result processing) should be handled by components.
"""

from __future__ import annotations

import re
from typing import Any, Dict, Optional, Sequence

from openai import AsyncOpenAI, OpenAIError

from ..core.context import ExecutionContext
from ..core.node import Node
from ..utils.client_cache import get_client_cache
from ..utils.config import get_config
from ..utils.logging import get_logger

logger = get_logger(__name__)


class LLMNode(Node):
    """
    Generic node for calling OpenAI chat completions API.

    Expects the payload to provide:
    - `messages`: List of chat messages (dict with 'role' and 'content')
    - `openai_model`: (Optional) model name, defaults to constructor value or config
    - `openai_temperature`: (Optional) temperature for generation
    - `openai_max_tokens`: (Optional) max tokens for generation
    - `openai_base_url`: (Optional) base URL for API, defaults to config
    - `openai_api_key`: (Optional) API key, defaults to config
    - `openai_no_think`: (Optional) enable no_think mode (disable thinking process), defaults to config or False

    Stores the response in:
    - `{response_key}`: The text content of the first choice
    - `{response_key}_usage`: Token usage information
    - `{response_key}_raw`: Full response object (if store_raw=True)
    """

    def __init__(
        self,
        model: str | None = None,
        messages_key: str = "messages",
        response_key: str = "llm_response",
        store_raw: bool = False,
        name: str | None = None,
    ) -> None:
        """
        Initialize the LLM node.

        Args:
            model: Default OpenAI model name. If None, uses config default.
            messages_key: Key in payload containing messages list.
            response_key: Key to store the response text.
            store_raw: If True, store the full response object.
            name: Optional name for the node. If None, uses class name.
        """
        super().__init__(name=name)
        self.model = model
        self.messages_key = messages_key
        self.response_key = response_key
        self.store_raw = store_raw
        self._client: Optional[AsyncOpenAI] = None

    def _get_client(self, base_url: Optional[str] = None, api_key: Optional[str] = None) -> AsyncOpenAI:
        """
        Get or create OpenAI client with proper configuration and caching.
        
        Uses client cache to reuse connections for better performance.
        """
        if self._client is None:
            client_cache = get_client_cache()
            self._client = client_cache.get_openai_client(
                base_url=base_url,
                api_key=api_key,
            )
        return self._client

    def _clean_redacted_reasoning(self, content: str) -> str:
        """
        Remove thinking/reasoning tags and their content from the response.
        
        Handles various formats:
        - <think>content</think>
        - <think>content</think>
        - <think>\n\ncontent\n\n</think>
        - Multiple occurrences
        - Self-closing tags like <redacted_reasoning/> or <think/>
        
        Args:
            content: Raw content from LLM response
            
        Returns:
            Cleaned content with thinking/reasoning tags removed
        """
        if not content:
            return content
        
        # Patterns to match various thinking/reasoning tag formats
        patterns = [
            r'<think>.*?</think>',  # <think>...</think>
            r'<think>.*?</think>',  # <think>...</think>
            r'<redacted_reasoning\s*/>',  # Self-closing <redacted_reasoning/>
            r'<think\s*/>',  # Self-closing <think/>
        ]
        
        cleaned = content
        for pattern in patterns:
            # Remove all occurrences (with DOTALL flag to match across newlines)
            cleaned = re.sub(pattern, '', cleaned, flags=re.DOTALL | re.IGNORECASE)
        
        # Clean up multiple consecutive newlines that might result from removal
        cleaned = re.sub(r'\n{3,}', '\n\n', cleaned)
        
        # Remove leading/trailing whitespace
        cleaned = cleaned.strip()
        
        return cleaned

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        """Execute the LLM call."""
        payload = context.payload
        messages: Optional[Sequence[Dict[str, Any]]] = payload.get(self.messages_key)

        if not messages:
            raise ValueError(
                f"`{self.messages_key}` is required. "
                "Expected a list of message dicts with 'role' and 'content' keys."
            )

        config = get_config()
        model = payload.get("openai_model", self.model or config.openai_model)
        
        # Get temperature: use payload value if set, otherwise config value
        # If null, temperature parameter will not be set in the request (API will use its default)
        temperature = payload.get("openai_temperature")
        if temperature is None:
            temperature = config.openai_temperature
        
        max_tokens = payload.get("openai_max_tokens", config.openai_max_tokens)
        base_url = payload.get("openai_base_url")
        api_key = payload.get("openai_api_key")
        no_think = payload.get("openai_no_think", config.openai_no_think)

        # Get configured client
        client = self._get_client(base_url=base_url, api_key=api_key)

        # Prepare messages - add /no_think instruction if enabled
        messages_list = list(messages)
        if no_think and messages_list:
            # Add /no_think instruction to the last user message as a fallback
            last_message = messages_list[-1]
            if last_message.get("role") == "user":
                content = last_message.get("content", "")
                # Only add if not already present
                if "/no_think" not in content:
                    last_message = last_message.copy()
                    last_message["content"] = content + " /no_think"
                    messages_list[-1] = last_message
                    logger.debug("Added /no_think instruction to user message")

        request_kwargs: Dict[str, Any] = {
            "model": model,
            "messages": messages_list,
        }
        if temperature is not None:
            request_kwargs["temperature"] = temperature
        if max_tokens is not None:
            request_kwargs["max_tokens"] = max_tokens
        
        # Add no_think mode support via extra_body (for Qwen and similar models)
        # Try multiple parameter formats for compatibility with different API implementations
        if no_think:
            # Some APIs use "no_think", others use "enable_thinking: false"
            # We'll try both formats to ensure compatibility
            request_kwargs["extra_body"] = {
                "no_think": True,
                "enable_thinking": False,
            }
            logger.info(f"No_think mode enabled for model {model} (extra_body: {request_kwargs['extra_body']})")

        try:
            logger.debug(f"Calling OpenAI API with model: {model}")
            completion = await client.chat.completions.create(**request_kwargs)
        except OpenAIError as exc:
            logger.error(f"OpenAI API request failed: {exc}")
            raise ValueError(f"OpenAI request failed: {exc}") from exc

        if not completion.choices:
            logger.warning("OpenAI API returned no choices")
            content = ""
        else:
            content = completion.choices[0].message.content or ""
        
        # Clean redacted_reasoning tags from content
        if content:
            original_length = len(content)
            content = self._clean_redacted_reasoning(content)
            cleaned_length = len(content)
            if original_length != cleaned_length:
                logger.debug(
                    f"Cleaned redacted_reasoning tags: {original_length} -> {cleaned_length} characters "
                    f"({original_length - cleaned_length} removed)"
                )

        usage = completion.usage.model_dump() if completion.usage else {}

        result_updates: Dict[str, Any] = {
            self.response_key: content,
            f"{self.response_key}_usage": usage,
        }

        if self.store_raw:
            result_updates[f"{self.response_key}_raw"] = completion.model_dump()

        logger.debug(f"LLM response received: {len(content)} characters")
        return context.update(**result_updates)
