from __future__ import annotations

from typing import List, Optional

from langchain.schema import Document
from langchain_community.vectorstores import Chroma

from ..core.context import ExecutionContext
from ..core.node import Node
from ..utils.embeddings import CustomEmbedding
from ..utils.logging import get_logger

logger = get_logger(__name__)


class ChromaIndexer(Node):
    """Write document chunks into a persisted Chroma vector store."""

    def __init__(
        self,
        collection_name: str = "pcb_docs",
        persist_directory: Optional[str] = None,
        embedding_model: Optional[str] = None,
        name: str | None = None,
    ) -> None:
        super().__init__(name=name)
        self.collection_name = collection_name
        self.persist_directory = persist_directory
        self.embedding_model = embedding_model

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        """Index documents into Chroma vector store."""
        payload = context.payload
        chunks: List[Document] = payload.get("chunks", [])
        if not chunks:
            raise ValueError("`chunks` missing; ensure MarkdownSplitter executed.")

        collection_name = payload.get(
            "chroma_collection_name",
            payload.get("collection_name", self.collection_name),
        )
        persist_directory = payload.get(
            "chroma_persist_directory",
            payload.get("persist_directory", self.persist_directory),
        )
        if not persist_directory:
            raise ValueError(
                "`persist_directory` must be provided to persist the Chroma store."
            )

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
            # Delete existing collection if it exists to ensure clean data for each task
            # This prevents data pollution from previous task executions with the same collection name
            # We create a temporary vector_store instance to check and delete the collection
            temp_vector_store = Chroma(
                collection_name=collection_name,
                embedding_function=embeddings,
                persist_directory=persist_directory,
            )
            
            try:
                # Try to delete the collection if it exists
                # This ensures each task starts with a clean collection
                temp_vector_store.delete_collection()
                logger.info(f"Deleted existing collection '{collection_name}' to ensure clean data")
            except Exception as delete_error:
                # Collection may not exist (first time), which is fine
                logger.debug(f"Collection '{collection_name}' does not exist (first time) or could not be deleted: {delete_error}")
            
            # Create fresh collection and add documents
            vector_store = Chroma(
                collection_name=collection_name,
                embedding_function=embeddings,
                persist_directory=persist_directory,
            )
            vector_store.add_documents(chunks)
            vector_store.persist()

            logger.info(
                f"Indexed {len(chunks)} chunks into Chroma collection '{collection_name}'"
            )
        except Exception as e:
            logger.error(
                f"Chroma indexing failed for collection '{collection_name}': {e}",
                exc_info=True,
            )
            raise

        return context.update(
            chroma_persist_directory=persist_directory,
            chroma_collection_name=collection_name,
            chunks_indexed=len(chunks),
        )

