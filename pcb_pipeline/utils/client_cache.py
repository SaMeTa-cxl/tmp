"""
Client caching utilities for PCB pipeline.

Provides caching for expensive client instances (OpenAI, Chroma, Embeddings)
to avoid recreating them on every operation.
"""

from __future__ import annotations

from typing import Any, Dict, Optional, TypeVar
from functools import lru_cache

from openai import AsyncOpenAI, OpenAI

from .config import get_config
from .logging import get_logger

logger = get_logger(__name__)

T = TypeVar("T")


class ClientCache:
    """
    Cache for client instances to avoid repeated initialization.
    
    This cache helps improve performance by reusing client connections.
    """

    def __init__(self) -> None:
        self._openai_clients: Dict[str, AsyncOpenAI] = {}
        self._openai_sync_clients: Dict[str, OpenAI] = {}
        self._embedding_clients: Dict[str, OpenAI] = {}

    def get_openai_client(
        self,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
    ) -> AsyncOpenAI:
        """
        Get or create an OpenAI async client with the given configuration.
        
        Clients are cached by a key derived from base_url and api_key.
        
        Args:
            base_url: Optional base URL for the API
            api_key: Optional API key
            
        Returns:
            Cached or new AsyncOpenAI client
        """
        config = get_config()
        cache_key = f"{base_url or config.openai_base_url}:{api_key or config.openai_api_key}"
        
        if cache_key not in self._openai_clients:
            client_kwargs: Dict[str, Any] = {}
            if base_url or config.openai_base_url:
                client_kwargs["base_url"] = base_url or config.openai_base_url
            if api_key or config.openai_api_key:
                client_kwargs["api_key"] = api_key or config.openai_api_key
            
            self._openai_clients[cache_key] = AsyncOpenAI(**client_kwargs)
            logger.debug(f"Created new OpenAI async client (cache key: {cache_key[:20]}...)")
        
        return self._openai_clients[cache_key]

    def get_openai_sync_client(
        self,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
    ) -> OpenAI:
        """
        Get or create an OpenAI sync client with the given configuration.
        
        Args:
            base_url: Optional base URL for the API
            api_key: Optional API key
            
        Returns:
            Cached or new OpenAI client
        """
        config = get_config()
        cache_key = f"{base_url or config.openai_base_url}:{api_key or config.openai_api_key}"
        
        if cache_key not in self._openai_sync_clients:
            client_kwargs: Dict[str, Any] = {}
            if base_url or config.openai_base_url:
                client_kwargs["base_url"] = base_url or config.openai_base_url
            if api_key or config.openai_api_key:
                client_kwargs["api_key"] = api_key or config.openai_api_key
            
            self._openai_sync_clients[cache_key] = OpenAI(**client_kwargs)
            logger.debug(f"Created new OpenAI sync client (cache key: {cache_key[:20]}...)")
        
        return self._openai_sync_clients[cache_key]

    def get_embedding_client(
        self,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
    ) -> OpenAI:
        """
        Get or create an embedding client with the given configuration.
        
        Args:
            base_url: Optional base URL for the embedding API
            api_key: Optional API key
            
        Returns:
            Cached or new OpenAI client for embeddings
        """
        config = get_config()
        cache_key = f"{base_url or config.embedding_base_url}:{api_key or config.embedding_api_key}"
        
        if cache_key not in self._embedding_clients:
            client_kwargs: Dict[str, Any] = {}
            if base_url or config.embedding_base_url:
                client_kwargs["base_url"] = base_url or config.embedding_base_url
            if api_key or config.embedding_api_key:
                client_kwargs["api_key"] = api_key or config.embedding_api_key
            
            self._embedding_clients[cache_key] = OpenAI(**client_kwargs)
            logger.debug(f"Created new embedding client (cache key: {cache_key[:20]}...)")
        
        return self._embedding_clients[cache_key]

    def clear(self) -> None:
        """Clear all cached clients."""
        self._openai_clients.clear()
        self._openai_sync_clients.clear()
        self._embedding_clients.clear()
        logger.debug("Client cache cleared")


# Global client cache instance
_global_client_cache = ClientCache()


def get_client_cache() -> ClientCache:
    """Get the global client cache instance."""
    return _global_client_cache

