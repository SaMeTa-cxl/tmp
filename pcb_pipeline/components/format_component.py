"""
Format conversion component that prepares prompts and processes LLM responses for formatting.
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List

from ..core.component import Component
from ..core.context import ExecutionContext
from ..core.node import Node
from ..nodes import LLMNode
from ..prompts.manager import get_prompt_manager
from ..utils.logging import get_logger

logger = get_logger(__name__)


class FormatInputProcessorNode(Node):
    """Node that processes compression result into format input."""

    def __init__(
        self,
        compression_result_key: str = "compression_result",
        data_key: str = "structured_parameters",
        name: str | None = None,
    ) -> None:
        super().__init__(name=name)
        self.compression_result_key = compression_result_key
        self.data_key = data_key

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        """Extract reasoning text from compression result or fallback to structured data."""
        payload = context.payload

        # Try compression result first
        compression_result = payload.get(self.compression_result_key, {})
        reasoning_text = (
            compression_result.get("reasoning")
            or compression_result.get("raw_response", "")
        )

        # Fallback to structured_parameters if compression_result not available
        if not reasoning_text:
            data: Dict[str, Any] | None = payload.get(self.data_key)
            if data:
                reasoning_text = json.dumps(data, ensure_ascii=False, indent=2)

        if not reasoning_text:
            raise ValueError(
                f"Neither `{self.compression_result_key}` nor `{self.data_key}` found. "
                "Format conversion requires reasoning output from compression stage."
            )

        return context.update(format_input_text=reasoning_text)


class FormatValidatorNode(Node):
    """Node that validates the requested output format. Only JSON is supported."""

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        """Validate and normalize the output format. Only JSON is supported."""
        # Force JSON format
        return context.update(validated_format="json")


class FormatPromptBuilderNode(Node):
    """Node that builds the format prompt."""

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        """Build messages for format LLM call."""
        payload = context.payload
        reasoning_text = payload.get("format_input_text", "")
        format_prompt_template = payload.get("format_prompt_template", "")
        fmt = payload.get("validated_format", "markdown")

        if not reasoning_text:
            raise ValueError("`format_input_text` is required for format conversion.")

        if not format_prompt_template:
            raise ValueError("`format_prompt_template` is required for format conversion.")

        # Fill template with reasoning_text and format placeholders
        # Force JSON format
        fmt = "json"
        user_content = format_prompt_template.replace("{reasoning_text}", reasoning_text)
        user_content = user_content.replace("{format_input_text}", reasoning_text)
        user_content = user_content.replace("{format}", fmt)
        
        # Add explicit JSON format requirement if not in template
        if '"答案"' not in user_content and '"原文出处"' not in user_content:
            user_content += "\n\n请将结果格式化为 JSON 格式，必须包含以下两个字段：\n- \"答案\": 提取的参数值\n- \"原文出处\": 包含原文引用的数组"

        # Use model's default system prompt (do not set system message explicitly)
        # Only include user message, let model use its default system prompt
        messages = [
            {"role": "user", "content": user_content},
        ]

        return context.update(format_messages=messages, formatted_type=fmt)


class FormatResultProcessorNode(Node):
    """Node that processes LLM response into JSON format with 答案 and 原文出处."""

    def __init__(
        self,
        result_key: str = "formatted_output",
        name: str | None = None,
    ) -> None:
        super().__init__(name=name)
        self.result_key = result_key

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        """Process LLM response into JSON format with required fields."""
        payload = context.payload
        llm_response = payload.get("llm_response", "")
        
        # Try to parse as JSON first
        json_result = None
        try:
            json_result = json.loads(llm_response)
        except (json.JSONDecodeError, ValueError):
            # If not valid JSON, try to extract JSON from the response
            # Look for JSON code blocks or JSON-like structures
            json_match = re.search(r'\{[^{}]*"答案"[^{}]*"原文出处"[^{}]*\}', llm_response, re.DOTALL)
            if json_match:
                try:
                    json_result = json.loads(json_match.group(0))
                except (json.JSONDecodeError, ValueError):
                    pass
        
        # If still no valid JSON, extract from reasoning text
        if json_result is None:
            compression_result = payload.get("compression_result", {})
            reasoning_text = compression_result.get("reasoning", "") or compression_result.get("raw_response", "")
            
            # Extract answer and source from reasoning text
            # Extract source citations - look for quoted text with citations like [1], [2]
            source_texts = []
            # Pattern 1: Find citations followed by quoted text
            citation_pattern = r'\[(\d+)\][^[]*?["""]([^"""]+)["""]'
            citation_matches = re.findall(citation_pattern, reasoning_text)
            for citation_num, quoted_text in citation_matches:
                source_texts.append(quoted_text.strip())
            
            # Pattern 2: Find all quoted text (may contain citations)
            quoted_pattern = r'["""]([^"""]+)["""]'
            quoted_matches = re.findall(quoted_pattern, reasoning_text)
            for quoted in quoted_matches:
                if quoted.strip() and quoted.strip() not in source_texts:
                    source_texts.append(quoted.strip())
            
            # Extract the answer/value from reasoning
            answer = ""
            # Look for patterns indicating the extracted value
            answer_patterns = [
                r'[Ee]xtracted [Vv]alue[:\s]+([^\n\.。]+)',
                r'[Cc]onclusion[:\s]+([^\n\.。]+)',
                r'结论[:\s]+([^\n\.。]+)',
                r'[Tt]he value is[:\s]+([^\n\.。]+)',
                r'[Tt]he (?:layer count|parameter|value)[:\s]+([^\n\.。]+)',
                r'[Ss]tate the (?:layer count|value)[:\s]+([^\n\.。]+)',
            ]
            for pattern in answer_patterns:
                match = re.search(pattern, reasoning_text, re.IGNORECASE)
                if match:
                    answer = match.group(1).strip()
                    # Remove trailing punctuation
                    answer = re.sub(r'[\.。，,;；:：]+$', '', answer).strip()
                    break
            
            # If no answer found, try to extract from the last sentence
            if not answer:
                # Split by sentences and take the last meaningful one
                sentences = re.split(r'[.!?。！？]\s+', reasoning_text)
                for sentence in reversed(sentences):
                    sentence = sentence.strip()
                    # Skip sentences that are just citations or too short
                    if len(sentence) > 10 and not re.match(r'^\[?\d+\]?', sentence):
                        answer = sentence
                        break
            
            # Build JSON result
            json_result = {
                "答案": answer if answer else "",
                "原文出处": source_texts[:10] if source_texts else []  # Limit to 10 sources
            }
        
        # Ensure required fields exist
        if not isinstance(json_result, dict):
            json_result = {}
        
        if "答案" not in json_result:
            json_result["答案"] = ""
        if "原文出处" not in json_result:
            json_result["原文出处"] = []
        
        # Ensure 原文出处 is a list
        if not isinstance(json_result["原文出处"], list):
            if isinstance(json_result["原文出处"], str):
                json_result["原文出处"] = [json_result["原文出处"]]
            else:
                json_result["原文出处"] = []
        
        # Convert to JSON string
        formatted_output = json.dumps(json_result, ensure_ascii=False, indent=2)

        return context.update(
            **{
                self.result_key: formatted_output,
                "formatted_type": "json",
                "format_usage": payload.get("llm_response_usage", {}),
                # Preserve llm_response and format_input_text for debugging and inspection
                "llm_response": payload.get("llm_response", ""),
                "format_input_text": payload.get("format_input_text", ""),
            }
        )


class FormatPromptInjectorNode(Node):
    """Node that injects format instructions into the payload."""

    def __init__(
        self,
        instructions: str | None,
        name: str | None = None,
    ) -> None:
        super().__init__(name=name)
        self.instructions = instructions

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        if self.instructions:
            return context.update(format_prompt_template=self.instructions)
        return context


def build_format_conversion_component(
    parameter_id: str | None = None,
    prompt_version: str = "latest",
) -> Component:
    """
    Component that formats compression results using parameter-specific format prompts.

    Args:
        parameter_id: Optional parameter ID. If provided, loads parameter-specific format prompt.
        prompt_version: Prompt version to use (default: "latest").

    Returns:
        Component with format conversion nodes configured.
    """
    # Load parameter-specific format prompt if provided
    format_instructions = None
    if parameter_id:
        prompt_manager = get_prompt_manager()
        format_instructions = prompt_manager.get_format_prompt(
            parameter_id, version=prompt_version
        )

    nodes: List[Node] = [
        FormatInputProcessorNode(name="format_input_processor"),
        FormatValidatorNode(name="format_validator"),
        FormatPromptInjectorNode(format_instructions),
        FormatPromptBuilderNode(name="format_prompt_builder"),
        LLMNode(
            messages_key="format_messages",
            response_key="llm_response",
            name="format_llm",
        ),
        FormatResultProcessorNode(name="format_result_processor"),
    ]

    return Component.from_nodes(name="format_conversion", nodes=nodes)
