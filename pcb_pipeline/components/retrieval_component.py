"""
Retrieval component that orchestrates BM25 and Chroma retrieval.

Handles document preparation, tokenization, keyword expansion, and result formatting.
"""

from __future__ import annotations

from typing import Any, Dict, List, Sequence

from langchain.schema import Document

from ..core.component import Component
from ..core.context import ExecutionContext
from ..core.node import Node
from ..nodes import BM25RetrieverNode, ChromaRetriever
from ..utils.config import get_config
from ..utils.logging import get_logger

logger = get_logger(__name__)


class DocumentPreprocessorNode(Node):
    """Node that prepares documents for BM25 retrieval."""

    def __init__(
        self,
        source_key: str = "chunks",
        output_key: str = "bm25_documents",
        name: str | None = None,
    ) -> None:
        super().__init__(name=name)
        self.source_key = source_key
        self.output_key = output_key

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        """Extract and prepare documents for BM25."""
        payload = context.payload
        documents: Sequence[Document | str] = payload.get(self.source_key, [])

        if not documents:
            logger.warning(f"No documents found in `{self.source_key}`")
            return context.update(**{self.output_key: []})

        # Convert to Document objects
        doc_list: List[Document] = []
        for item in documents:
            if isinstance(item, Document):
                doc_list.append(item)
            else:
                doc_list.append(Document(page_content=str(item)))

        return context.update(**{self.output_key: doc_list})


class QueryEnhancerNode(Node):
    """
    Node that enhances query by combining original query with parameter keywords.
    
    Creates an enhanced_query by concatenating:
    - Original query (if available)
    - Parameter keywords (if available)
    
    The enhanced_query is used by ChromaRetriever for semantic search to improve
    retrieval accuracy by incorporating domain-specific keywords.
    
    Note: BM25RetrieverNode uses parameter_keywords directly, so it doesn't need enhanced_query.
    """

    def __init__(
        self,
        query_key: str = "query",
        keywords_key: str = "parameter_keywords",
        enhanced_query_key: str = "enhanced_query",
        name: str | None = None,
    ) -> None:
        super().__init__(name=name)
        self.query_key = query_key
        self.keywords_key = keywords_key
        self.enhanced_query_key = enhanced_query_key

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        """
        Enhance query by combining original query with parameter keywords.
        
        The enhanced query is created by concatenating:
        1. Original query (if available)
        2. Parameter keywords joined with spaces (if available)
        
        This enhanced query is used by ChromaRetriever for better semantic search.
        """
        payload = context.payload
        query: str = payload.get(self.query_key, "")
        keywords: Sequence[str] = payload.get(self.keywords_key, [])

        # Build enhanced query by combining query and keywords
        parts: List[str] = []
        
        if query:
            parts.append(query)
        
        if keywords:
            # Join keywords with spaces
            keywords_text = " ".join(str(kw) for kw in keywords if kw)
            if keywords_text:
                parts.append(keywords_text)
        
        if not parts:
            # If neither query nor keywords are available, return context unchanged
            logger.warning("No query or keywords available for enhancement")
            return context

        enhanced_query = " ".join(parts)
        logger.debug(
            f"Enhanced query created: {len(query)} chars query + {len(keywords)} keywords = "
            f"{len(enhanced_query)} chars total"
        )
        
        return context.update(**{self.enhanced_query_key: enhanced_query})


class BM25ResultFormatterNode(Node):
    """Node that formats BM25 results into standardized format."""

    def __init__(
        self,
        bm25_results_key: str = "bm25_results",
        output_key: str = "bm25_results",
        name: str | None = None,
    ) -> None:
        super().__init__(name=name)
        self.bm25_results_key = bm25_results_key
        self.output_key = output_key

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        """Format BM25 results with texts, metadata, and scores."""
        payload = context.payload

        results: Sequence[Document] = payload.get(self.bm25_results_key, [])

        formatted_results: List[Dict[str, Any]] = []
        for idx, doc in enumerate(results):
            # BM25Retriever returns Document objects, but doesn't include scores in metadata
            # We'll use a default score or index-based score
            # Note: LangChain's BM25Retriever doesn't expose scores directly
            # For now, we use a placeholder score (could be enhanced later)
            score = doc.metadata.get("score", 1.0 - idx * 0.1) if doc.metadata else (1.0 - idx * 0.1)

            formatted_results.append(
                {
                    "text": doc.page_content,
                    "metadata": doc.metadata or {},
                    "score": float(score),
                }
            )

        logger.debug(f"Formatted {len(formatted_results)} BM25 results")
        return context.update(**{self.output_key: formatted_results})


def build_retrieval_component() -> Component:
    """
    Component that executes hybrid BM25 (lexical) + Chroma (vector) retrieval.

    Expects the payload to contain:
    - `query`: user question / search text
    - `parameter_keywords`: optional list of parameter-specific keywords
    - `chunks`: optional list of Document objects for BM25
    - `chroma_persist_directory`: path to the Chroma store
    - `chroma_collection_name`: Chroma collection name (optional)
    - `embedding_model`: Embedding model (optional)
    - `embedding_top_k`: Chroma top-k (optional, from embedding.top_k config)
    - `bm25_top_k`: BM25 top-k (optional)

    Produces:
    - `enhanced_query`: Enhanced query combining original query and keywords (used by ChromaRetriever)
    - `bm25_results`: List of BM25 retrieval results (dicts with text, metadata, score)
    - `{chroma_result_key}`: List of Chroma retrieval results (dicts with text, metadata, score)
      (default: `chroma_results`, configurable via chroma.result_key)
    """
    # Get chroma_result_key from config
    config = get_config()
    chroma_result_key = config.chroma_result_key
    
    nodes: List[Node] = [
        DocumentPreprocessorNode(name="bm25_document_preprocessor"),
        QueryEnhancerNode(name="query_enhancer"),
        BM25RetrieverNode(name="bm25_retriever"),
        BM25ResultFormatterNode(name="bm25_result_formatter"),
        ChromaRetriever(result_key=chroma_result_key, name="chroma_retriever"),
    ]

    return Component.from_nodes(name="hybrid_retrieval", nodes=nodes)
