from __future__ import annotations

from ..core.component import Component
from ..nodes import ChromaIndexer, MarkdownLoader, MarkdownSplitter


def build_knowledge_component() -> Component:
    """Component that ingests markdown into a Chroma vector store."""

    nodes = [
        MarkdownLoader(name="markdown_loader"),
        MarkdownSplitter(name="markdown_splitter"),
        ChromaIndexer(name="chroma_indexer"),
    ]
    return Component.from_nodes(name="knowledge_ingestion", nodes=nodes)

