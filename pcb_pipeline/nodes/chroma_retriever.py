"""
Generic Chroma vector retrieval node.

Performs similarity search on a Chroma vector store. All business logic
(embedding model selection, result formatting) should be handled by components.
"""

from __future__ import annotations
import re
from typing import List, Optional, Tuple

import httpx
from langchain.schema import Document
from langchain_community.vectorstores import Chroma

from ..core.context import ExecutionContext
from ..core.node import Node
from ..utils.embeddings import CustomEmbedding
from ..utils.logging import get_logger

logger = get_logger(__name__)


class ChromaRetriever(Node):
    """
    Generic Chroma vector retrieval node.

    Expects the payload to provide:
    - `enhanced_query`: Enhanced search query string (preferred, combines query + keywords)
    - `query`: Search query string (fallback if enhanced_query not available)
    - `chroma_persist_directory`: Path to Chroma database
    - `chroma_collection_name`: Collection name (optional)
    - `embedding_model`: Embedding model name (optional)
    - `embedding_top_k`: Number of results (optional, from embedding.top_k config)

    Stores results in:
    - `{result_key}`: List of dicts with 'text', 'metadata', 'score'
    - `chroma_documents`: List of LangChain Document objects
"""

    def __init__(
        self,
        result_key: str = "chroma_results",
        top_k: int = 5,
        name: str | None = None,
    ) -> None:
        super().__init__(name=name)
        self.result_key = result_key
        self.top_k = top_k

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        """Execute Chroma similarity search."""
        payload = context.payload

        # Use query directly
        query: str | None = payload.get("query")
        if not query:
            raise ValueError("`query` is required for Chroma retrieval.")

        persist_directory: Optional[str] = payload.get("chroma_persist_directory")
        if not persist_directory:
            raise ValueError(
                "`chroma_persist_directory` is required to open Chroma store."
            )

        collection_name = payload.get("chroma_collection_name", "pcb_docs")
        # Use embedding_top_k from config, fallback to constructor default
        top_k = payload.get("embedding_top_k") or self.top_k

        # Get embedding configuration from payload or config
        embedding_base_url = payload.get("embedding_base_url")
        embedding_api_key = payload.get("embedding_api_key")
        embedding_model = payload.get("embedding_model")

        # Create custom embedding instance
        embeddings = CustomEmbedding(
            base_url=embedding_base_url,
            api_key=embedding_api_key,
            model=embedding_model,
        )
        
        try:
            vector_store = Chroma(
                collection_name=collection_name,
                embedding_function=embeddings,
                persist_directory=persist_directory,
            )

            # Perform similarity search
            results = vector_store.similarity_search_with_score(query, k=top_k)
        except Exception as e:
            logger.error(
                f"Chroma retrieval failed for collection '{collection_name}': {e}",
                exc_info=True,
            )
            raise

        # Deduplicate results based on text content (before rerank to reduce API calls)
        # Simple deduplication: remove exact duplicates, keep the one with higher score
        seen_texts: dict[str, Tuple[Document, float]] = {}
        
        for doc, score in results:
            # Normalize text for deduplication (remove extra whitespace)
            normalized_text = " ".join(doc.page_content.strip().split())
            
            if normalized_text in seen_texts:
                # If duplicate found, keep the one with higher score
                existing_doc, existing_score = seen_texts[normalized_text]
                if score > existing_score:
                    seen_texts[normalized_text] = (doc, score)
            else:
                # New unique text
                seen_texts[normalized_text] = (doc, score)
        
        # Convert back to list, maintaining original order (first occurrence)
        deduplicated_results: List[Tuple[Document, float]] = []
        seen_in_order: set[str] = set()
        for doc, score in results:
            normalized_text = " ".join(doc.page_content.strip().split())
            if normalized_text not in seen_in_order:
                deduplicated_results.append(seen_texts[normalized_text])
                seen_in_order.add(normalized_text)
        
        # Log deduplication statistics
        duplicates_removed = len(results) - len(deduplicated_results)
        if duplicates_removed > 0:
            logger.info(
                f"Chroma deduplication: {len(results)} results -> {len(deduplicated_results)} unique results "
                f"({duplicates_removed} duplicates removed)"
            )
        
        results = deduplicated_results

        # Apply rerank if configured
        rerank_base_url = payload.get("rerank_base_url")
        rerank_api_key = payload.get("rerank_api_key")
        rerank_model = payload.get("rerank_model")
        rerank_top_n = payload.get("rerank_top_n")
        
        if rerank_base_url and rerank_api_key and rerank_model and len(results) > 0:
            try:
                logger.debug(f"Applying rerank with model '{rerank_model}' on {len(results)} results")
                # Use the same query (enhanced_query or query) for reranking
                results = await self._rerank_results(
                    query=query,
                    results=results,
                    base_url=rerank_base_url,
                    api_key=rerank_api_key,
                    model=rerank_model,
                    top_n=rerank_top_n or len(results),
                )
                logger.debug(f"Rerank completed, returned {len(results)} results")
            except Exception as e:
                logger.warning(
                    f"Rerank failed, using original results: {e}",
                    exc_info=True,
                )
                # Continue with original results if rerank fails

        # Serialize results and ensure source_file/file_index are present
        serialized: List[dict] = []
        for doc, score in results:
            metadata = doc.metadata.copy() if doc.metadata else {}
            
            # If source_file or file_index are missing, try to extract from text
            # This handles legacy data that was indexed before MarkdownLoader was fixed
            if "source_file" not in metadata or "file_index" not in metadata:
                # Try to extract from text if it starts with "# File: {filename}"
                file_match = re.match(r"^# File: (.+?)\n\n", doc.page_content, re.MULTILINE)
                if file_match:
                    extracted_filename = file_match.group(1).strip()
                    if "source_file" not in metadata:
                        metadata["source_file"] = extracted_filename
                    # For file_index, we can't reliably extract it, so set to 0 as default
                    if "file_index" not in metadata:
                        metadata["file_index"] = 0
                    logger.debug(
                        f"Extracted source_file '{extracted_filename}' from text for legacy document"
                    )
            
            serialized.append(
                {
                    "text": doc.page_content,
                    "metadata": metadata,
                    "score": float(score),
                }
            )

        logger.debug(f"Chroma retrieval returned {len(serialized)} results")
        return context.update(
            **{
                self.result_key: serialized,
                "chroma_documents": [doc for doc, _ in results],
            }
        )

    async def _rerank_results(
        self,
        query: str,
        results: List[Tuple[Document, float]],
        base_url: str,
        api_key: str,
        model: str,
        top_n: int,
    ) -> List[Tuple[Document, float]]:
        """
        Rerank retrieval results using a rerank API.
        
        Args:
            query: Search query string
            results: List of (Document, score) tuples from initial retrieval
            base_url: Rerank API base URL
            api_key: Rerank API key
            model: Rerank model name
            top_n: Number of top results to return after reranking
            
        Returns:
            List of (Document, score) tuples, reranked and limited to top_n
        """
        if not results:
            return results
        
        # Prepare documents for rerank API
        documents = [doc.page_content for doc, _ in results]
        
        # Build rerank API URL
        rerank_url = f"{base_url.rstrip('/')}/rerank"
        
        # Prepare request payload
        payload = {
            "query": query,
            "documents": documents,
            "model": model,
            "top_n": min(top_n, len(documents)),  # Don't request more than available
        }
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        }
        
        # Make async HTTP request
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                response = await client.post(
                    rerank_url,
                    headers=headers,
                    json=payload,
                )
                response.raise_for_status()
                rerank_data = response.json()
            except httpx.HTTPStatusError as e:
                logger.error(
                    f"Rerank API returned error status {e.response.status_code}: {e.response.text}"
                )
                raise
            except httpx.RequestError as e:
                logger.error(f"Rerank API request failed: {e}")
                raise
            except Exception as e:
                logger.error(f"Unexpected error during rerank: {e}")
                raise
        
        # Parse rerank results
        # Expected format: {"results": [{"index": 0, "relevance_score": 0.95}, ...]}
        if "results" not in rerank_data:
            logger.warning(f"Rerank API response missing 'results' field: {rerank_data}")
            return results
        
        rerank_results = rerank_data["results"]
        
        # Reorder original results based on rerank scores
        # Note: Deduplication is already done before rerank, so we don't need to deduplicate here
        reranked: List[Tuple[Document, float]] = []
        
        for item in rerank_results:
            index = item.get("index")
            relevance_score = item.get("relevance_score", 0.0)
            
            if index is not None and 0 <= index < len(results):
                doc, _ = results[index]
                # Use rerank relevance_score as the new score
                reranked.append((doc, float(relevance_score)))
            else:
                logger.warning(
                    f"Rerank result has invalid index {index} (valid range: 0-{len(results)-1})"
                )
        
        # If rerank returned fewer results than expected, log a warning
        if len(reranked) < len(results):
            logger.debug(
                f"Rerank returned {len(reranked)} results, expected up to {len(results)}"
            )
        
        return reranked
