"""
Compression component that prepares prompts and processes LLM responses for PCB parameter extraction.
"""

from __future__ import annotations

from typing import Any, Dict, List, Sequence

from ..core.component import Component
from ..core.context import ExecutionContext
from ..core.node import Node
from ..nodes import LLMNode
from ..prompts.manager import get_prompt_manager
from ..utils.config import get_config
from ..utils.logging import get_logger

logger = get_logger(__name__)

DEFAULT_COMPRESSION_INSTRUCTIONS = """Analyze the provided context documents to extract the requested PCB parameter.
Provide your reasoning process, direct quotes from the source documents with citations (e.g., [1], [2]), and the extracted value or conclusion.
Do not format as JSON or structured data - just provide clear reasoning and citations.
"""


class RetrievalResultCombinerNode(Node):
    """Node that combines and normalizes BM25 and Chroma retrieval results."""

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        """
        Combine retrieval results from different sources with deduplication.
        
        Deduplication strategy:
        - Use normalized text content as the deduplication key
        - If the same text appears in both BM25 and Chroma results, keep the one with higher score
        - Track which sources contributed to each result
        """
        payload = context.payload
        # Get chroma_result_key from config
        config = get_config()
        chroma_result_key = config.chroma_result_key
        
        bm25_results: Sequence[Dict[str, Any]] = payload.get("bm25_results", [])
        chroma_results: Sequence[Dict[str, Any]] = payload.get(chroma_result_key, [])

        # Normalize text for deduplication (strip whitespace, normalize newlines)
        def normalize_text(text: str) -> str:
            """Normalize text for deduplication comparison."""
            if not text:
                return ""
            # Strip leading/trailing whitespace and normalize whitespace
            normalized = " ".join(text.strip().split())
            return normalized

        # Use a dictionary to track unique results by normalized text
        # Key: normalized text, Value: result dict with highest score
        unique_results: Dict[str, Dict[str, Any]] = {}

        # Process BM25 results
        for item in bm25_results:
            text = item.get("text", "")
            normalized_text = normalize_text(text)
            if not normalized_text:
                continue
            
            score = float(item.get("score", 0.0))
            
            if normalized_text not in unique_results:
                # First occurrence, add it
                unique_results[normalized_text] = {
                    "source": "bm25",
                    "sources": ["bm25"],  # Track all sources
                    "text": text,  # Keep original text (not normalized)
                    "score": score,
                    "metadata": item.get("metadata", {}),
                }
            else:
                # Duplicate found, keep the one with higher score
                existing = unique_results[normalized_text]
                if score > existing["score"]:
                    existing["score"] = score
                    existing["source"] = "bm25"  # Update primary source to higher score
                # Always add source to sources list if not already present
                if "bm25" not in existing["sources"]:
                    existing["sources"].append("bm25")

        # Process Chroma results
        for item in chroma_results:
            text = item.get("text", "")
            normalized_text = normalize_text(text)
            if not normalized_text:
                continue
            
            score = float(item.get("score", 0.0))
            
            if normalized_text not in unique_results:
                # First occurrence, add it
                unique_results[normalized_text] = {
                    "source": "chroma",
                    "sources": ["chroma"],  # Track all sources
                    "text": text,  # Keep original text (not normalized)
                    "score": score,
                    "metadata": item.get("metadata", {}),
                }
            else:
                # Duplicate found, keep the one with higher score
                existing = unique_results[normalized_text]
                if score > existing["score"]:
                    existing["score"] = score
                    existing["source"] = "chroma"  # Update primary source to higher score
                # Always add source to sources list if not already present
                if "chroma" not in existing["sources"]:
                    existing["sources"].append("chroma")

        # Convert to list and sort by score (descending)
        combined = list(unique_results.values())
        combined.sort(key=lambda x: x["score"], reverse=True)

        # Log deduplication statistics
        total_before = len(bm25_results) + len(chroma_results)
        total_after = len(combined)
        duplicates_removed = total_before - total_after
        
        if duplicates_removed > 0:
            logger.debug(
                f"Deduplication: {total_before} results -> {total_after} unique results "
                f"({duplicates_removed} duplicates removed)"
            )
        
        # Log warning if no results, but don't raise error (allow empty results for debugging)
        if not combined:
            logger.warning(
                f"No retrieval results to combine. "
                f"bm25_results: {len(bm25_results)}, chroma_results: {len(chroma_results)}"
            )

        return context.update(combined_retrieval_results=combined)


class ContextLimiterNode(Node):
    """Node that limits the number of context chunks used for compression."""

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        """Limit context chunks based on max_context setting."""
        payload = context.payload
        combined: List[Dict[str, Any]] = payload.get("combined_retrieval_results", [])

        config = get_config()
        max_context = payload.get("compression_max_context", config.compression_max_context)
        limited_context = combined[:max_context]

        return context.update(limited_context=limited_context)


class ContextFormatterNode(Node):
    """Node that formats context chunks into a readable block."""

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        """Format context chunks into a formatted text block."""
        payload = context.payload
        limited_context: List[Dict[str, Any]] = payload.get("limited_context", [])

        context_block = "\n\n".join(
            f"[{idx+1}] ({chunk['source']} score={chunk['score']:.3f}) {chunk['text']}"
            for idx, chunk in enumerate(limited_context)
        )

        return context.update(context_block=context_block)


class CompressionPromptBuilderNode(Node):
    """Node that builds the compression prompt from formatted context."""

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        """Build messages for compression LLM call."""
        payload = context.payload
        query: str | None = payload.get("query")
        if not query:
            raise ValueError("`query` is required for compression.")

        context_block: str = payload.get("context_block", "")
        if not context_block:
            raise ValueError("`context_block` is required. Ensure context formatting completed.")

        # Get prompt template (loaded by PromptInjectorNode)
        prompt_template = payload.get("compression_instructions", DEFAULT_COMPRESSION_INSTRUCTIONS)

        # Fill template with query and context_block placeholders
        # Directly use the template and replace placeholders
        user_prompt = prompt_template.replace("{query}", query).replace("{context_block}", context_block)

        # Only include user message, let model use its default system prompt
        messages = [
            {"role": "user", "content": user_prompt},
        ]

        return context.update(compression_messages=messages)


class CompressionResultProcessorNode(Node):
    """Node that processes LLM response and formats it for downstream use."""

    def __init__(
        self,
        result_key: str = "compression_result",
        name: str | None = None,
    ) -> None:
        super().__init__(name=name)
        self.result_key = result_key

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        """Process LLM response into compression result format."""
        payload = context.payload
        llm_response = payload.get("llm_response", "")

        # Store the raw reasoning text
        compression_result = {
            "reasoning": llm_response,
            "raw_response": llm_response,
        }

        return context.update(
            **{
                self.result_key: compression_result,
                "compression_raw_response": llm_response,
                "compression_usage": payload.get("llm_response_usage", {}),
            }
        )


class PromptInjectorNode(Node):
    """Node that injects compression instructions into the payload."""

    def __init__(
        self,
        instructions: str | None,
        name: str | None = None,
    ) -> None:
        super().__init__(name=name)
        self.instructions = (
            instructions or DEFAULT_COMPRESSION_INSTRUCTIONS
        )

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        return context.update(compression_instructions=self.instructions)


def build_compression_component(
    parameter_id: str | None = None,
    prompt_version: str = "latest",
) -> Component:
    """
    Component that compresses retrieved evidence using parameter-specific prompts.

    Args:
        parameter_id: Optional parameter ID. If provided, loads parameter-specific prompt.
        prompt_version: Prompt version to use (default: "latest").

    Returns:
        Component with compression nodes configured.
    """
    # Load parameter-specific prompt if provided
    compression_instructions = None
    if parameter_id:
        prompt_manager = get_prompt_manager()
        compression_instructions = prompt_manager.get_compression_prompt(
            parameter_id, version=prompt_version
        )

    nodes: List[Node] = [
        PromptInjectorNode(compression_instructions),
        RetrievalResultCombinerNode(name="retrieval_result_combiner"),
        ContextLimiterNode(name="context_limiter"),
        ContextFormatterNode(name="context_formatter"),
        CompressionPromptBuilderNode(name="compression_prompt_builder"),
        LLMNode(
            messages_key="compression_messages",
            response_key="llm_response",
            name="compression_llm",
        ),
        CompressionResultProcessorNode(name="compression_result_processor"),
    ]

    return Component.from_nodes(name="compression", nodes=nodes)
