"""
Custom embedding implementation for PCB pipeline.

Provides a custom Embedding class that uses OpenAI-compatible API for generating embeddings.
"""

from __future__ import annotations

from typing import List, Optional

from langchain_core.embeddings import Embeddings
from openai import OpenAI

from .client_cache import get_client_cache
from .config import get_config
from .logging import get_logger

logger = get_logger(__name__)


class CustomEmbedding(Embeddings):
    """
    Custom embedding class that uses OpenAI-compatible API for generating embeddings.

    Supports configuration via config.yaml or environment variables.
    """

    def __init__(
        self,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
    ) -> None:
        """
        Initialize custom embedding.

        Args:
            base_url: Base URL for the embedding API (default: from config)
            api_key: API key for authentication (default: from config)
            model: Model name to use (default: from config)
        """
        config = get_config()

        self.base_url = base_url or config.embedding_base_url or "http://192.168.140.45:9090/v1"
        self.api_key = api_key or config.embedding_api_key or "gpustack_01eb198034c276cf_49624abe44e912468fc1eef53382c1d4"
        self.model = model or config.embedding_model or "Qwen3-Embedding-0.6B"

        self._client: Optional[OpenAI] = None

    @property
    def client(self) -> OpenAI:
        """
        Lazy initialization of OpenAI client with caching.
        
        The client is retrieved from cache or created on first access and reused.
        """
        if self._client is None:
            client_cache = get_client_cache()
            self._client = client_cache.get_embedding_client(
                base_url=self.base_url,
                api_key=self.api_key,
            )
        return self._client

    def embed_query(self, text: str) -> List[float]:
        """
        Generate embedding for a single query text.

        Args:
            text: Text to generate embedding for.

        Returns:
            List of float values representing the embedding vector.
        """
        try:
            response = self.client.embeddings.create(
                model=self.model,
                input=[text],
            )
            embedding = response.data[0].embedding
            logger.debug(f"Generated embedding for query (length: {len(embedding)})")
            return embedding
        except Exception as e:
            logger.error(f"Error generating embedding for query: {e}")
            raise

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a list of documents.

        Args:
            texts: List of texts to generate embeddings for.

        Returns:
            List of embedding vectors, one for each input text.
        """
        try:
            response = self.client.embeddings.create(
                model=self.model,
                input=texts,
            )
            embeddings = [item.embedding for item in response.data]
            logger.debug(f"Generated embeddings for {len(embeddings)} documents")
            return embeddings
        except Exception as e:
            logger.error(f"Error generating embeddings for documents: {e}")
            raise

