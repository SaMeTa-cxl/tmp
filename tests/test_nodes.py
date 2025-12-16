"""
Tests for pipeline nodes.
"""

from __future__ import annotations

import pytest
from pathlib import Path

from pcb_pipeline.core.context import ExecutionContext
from pcb_pipeline.nodes import (
    MarkdownLoader,
    MarkdownSplitter,
    ParameterMetadataNode,
    PromptLoaderNode,
    LLMNode,
)


class TestMarkdownLoader:
    """Test MarkdownLoader node."""

    @pytest.mark.asyncio
    async def test_load_markdown(self, sample_markdown):
        """Test loading markdown text."""
        context = ExecutionContext(
            payload={"markdown_text": sample_markdown},
            metadata={"document_id": "test_doc"},
        )
        node = MarkdownLoader()
        result = await node.run(context)
        assert "documents" in result.payload
        assert len(result.payload["documents"]) == 1
        assert result.payload["documents"][0].page_content == sample_markdown

    @pytest.mark.asyncio
    async def test_missing_markdown_text(self):
        """Test error when markdown_text is missing."""
        context = ExecutionContext(payload={})
        node = MarkdownLoader()
        with pytest.raises(ValueError, match="markdown_text"):
            await node.run(context)


class TestMarkdownSplitter:
    """Test MarkdownSplitter node."""

    @pytest.mark.asyncio
    async def test_split_documents(self, sample_markdown):
        """Test splitting documents into chunks."""
        context = ExecutionContext(
            payload={"documents": [{"page_content": sample_markdown, "metadata": {}}]}
        )
        # Convert to LangChain Document format
        from langchain.schema import Document
        context.payload["documents"] = [
            Document(page_content=sample_markdown, metadata={})
        ]

        node = MarkdownSplitter(chunk_size=100, chunk_overlap=20)
        result = await node.run(context)
        assert "chunks" in result.payload
        assert len(result.payload["chunks"]) > 0


class TestParameterMetadataNode:
    """Test ParameterMetadataNode."""

    @pytest.mark.asyncio
    async def test_inject_metadata(self):
        """Test injecting parameter metadata."""
        context = ExecutionContext(payload={})
        node = ParameterMetadataNode(
            parameter_id="layers", name="Layer Count", tags=["structure"]
        )
        result = await node.run(context)
        assert result.payload["parameter_id"] == "layers"
        assert result.payload["parameter_name"] == "Layer Count"
        assert result.payload["parameter_tags"] == ["structure"]


class TestPromptLoaderNode:
    """Test PromptLoaderNode."""

    @pytest.mark.asyncio
    async def test_load_prompt(self, temp_dir):
        """Test loading a prompt file."""
        prompt_file = temp_dir / "test_prompt.md"
        prompt_file.write_text("Test prompt content", encoding="utf-8")

        context = ExecutionContext(payload={})
        node = PromptLoaderNode(prompt_path=prompt_file, output_key="prompt")
        result = await node.run(context)
        assert result.payload["prompt"] == "Test prompt content"

    async def test_missing_prompt_file(self, temp_dir):
        """Test error when prompt file doesn't exist."""
        prompt_file = temp_dir / "nonexistent.md"
        with pytest.raises(FileNotFoundError):
            PromptLoaderNode(prompt_path=prompt_file, output_key="prompt")

