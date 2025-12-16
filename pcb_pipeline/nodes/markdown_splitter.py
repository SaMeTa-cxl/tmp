from __future__ import annotations

import os
from pathlib import Path
from typing import Callable, List, Optional

from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter

from ..core.context import ExecutionContext
from ..core.node import Node
from ..utils.config import get_config
from ..utils.logging import get_logger

logger = get_logger(__name__)


class MarkdownSplitter(Node):
    """Split markdown documents into smaller overlapping chunks."""

    def __init__(
        self,
        chunk_size: int = 500,
        chunk_overlap: int = 50,
        min_chunk_size: int = 100,
        name: str | None = None,
    ) -> None:
        super().__init__(name=name)
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.min_chunk_size = min_chunk_size
        self._tokenizer: Optional[object] = None  # Cached tokenizer instance
        self._tokenizer_model: Optional[str] = None  # Cached model name for tokenizer

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        documents: List[Document] = context.payload.get("documents", [])
        if not documents:
            raise ValueError("`documents` missing; ensure MarkdownLoader ran first.")

        chunk_size = context.payload.get("chunk_size", self.chunk_size)
        chunk_overlap = context.payload.get("chunk_overlap", self.chunk_overlap)
        min_chunk_size = context.payload.get("min_chunk_size", self.min_chunk_size)
        
        # Initialize Qwen3 tokenizer for token counting
        # Get model name from config or payload
        config = get_config()
        model_name = context.payload.get("openai_model") or config.openai_model
        
        # Initialize tokenizer (cached per instance, reload if model changes)
        if self._tokenizer is None or self._tokenizer_model != model_name:
            self._tokenizer = self._get_qwen_tokenizer(model_name)
            self._tokenizer_model = model_name
        
        tokenizer = self._tokenizer
        
        def count_tokens(text: str) -> int:
            """Count tokens in text using Qwen3 tokenizer."""
            if tokenizer is None:
                raise ValueError(
                    "Qwen3 tokenizer is required for token counting. "
                    "Please configure 'tokenizer_local_path' in config.yaml and ensure the tokenizer is available."
                )
            # Use Qwen tokenizer
            tokens = tokenizer.encode(text, add_special_tokens=False)
            return len(tokens)

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=count_tokens,
        )
        chunks = splitter.split_documents(documents)
        
        # Merge small chunks with next chunks until all chunks meet minimum size
        merged_chunks = self._merge_small_chunks(chunks, min_chunk_size, count_tokens)
        
        return context.update(chunks=merged_chunks)
    
    def _get_qwen_tokenizer(self, model_name: str):
        """
        Get Qwen3 tokenizer for token counting from configured path.
        
        Args:
            model_name: Name of the model (e.g., "Qwen3-32B-1") - not used, always uses Qwen3 tokenizer
            
        Returns:
            Tokenizer instance or None if unavailable (will raise ValueError when used)
        """
        config = get_config()
        
        # Only load tokenizer from configured path
        if not config.tokenizer_local_path:
            logger.error("No tokenizer_local_path configured. Qwen3 tokenizer is required for token counting.")
            return None
        
        # Resolve tokenizer path
        configured_path = Path(config.tokenizer_local_path)
        # If relative path, resolve relative to project root
        if not configured_path.is_absolute():
            project_root = Path(__file__).resolve().parent.parent.parent
            logger.info(f"Resolving relative tokenizer path. Project root: {project_root}")
            
            # Verify project root by checking for expected files/directories
            expected_markers = ["main.py", "pcb_pipeline", "config.yaml", "requirements.txt"]
            missing_markers = []
            for marker in expected_markers:
                marker_path = project_root / marker
                if not marker_path.exists():
                    missing_markers.append(marker)
            
            if missing_markers:
                logger.warning(
                    f"Project root verification: Some expected markers are missing: {missing_markers}. "
                    f"Project root might be incorrect: {project_root}"
                )
            else:
                logger.debug(f"Project root verified: {project_root} (all expected markers found)")
            
            tokenizer_path = project_root / configured_path
            logger.info(f"Resolved tokenizer path (relative): {configured_path} -> {tokenizer_path}")
        else:
            tokenizer_path = configured_path
            logger.info(f"Using absolute tokenizer path: {tokenizer_path}")
        
        if not tokenizer_path.exists():
            logger.error(f"Configured tokenizer path does not exist: {tokenizer_path}. Qwen3 tokenizer is required for token counting.")
            return None
        
        # Try to load tokenizer from configured path
        try:
            from modelscope import AutoTokenizer as ModelScopeTokenizer
            
            tokenizer = ModelScopeTokenizer.from_pretrained(
                str(tokenizer_path),
                trust_remote_code=True
            )
            logger.info(f"Loaded Qwen3-32B tokenizer from configured path: {tokenizer_path}")
            return tokenizer
        except ImportError:
            logger.error("ModelScope library not available. Qwen3 tokenizer is required for token counting.")
            return None
        except Exception as e:
            logger.error(f"Failed to load tokenizer from configured path {tokenizer_path}: {e}. Qwen3 tokenizer is required for token counting.")
            return None
    
    def _merge_small_chunks(
        self, 
        chunks: List[Document], 
        min_chunk_size: int,
        length_function: Callable[[str], int] = len
    ) -> List[Document]:
        """
        Merge chunks that are smaller than min_chunk_size with the next chunk.
        
        Args:
            chunks: List of Document chunks to process
            min_chunk_size: Minimum size (in tokens or characters) for each chunk
            length_function: Function to calculate chunk size (default: len for characters)
            
        Returns:
            List of merged Document chunks, all meeting the minimum size requirement
        """
        if not chunks:
            return chunks
        
        merged: List[Document] = []
        i = 0
        
        while i < len(chunks):
            current_chunk = chunks[i]
            current_content = current_chunk.page_content
            current_size = length_function(current_content)
            
            # If current chunk is already large enough, add it directly
            if current_size >= min_chunk_size:
                merged.append(current_chunk)
                i += 1
                continue
            
            # Otherwise, merge with subsequent chunks until we reach min_chunk_size
            merged_content = current_content
            merged_metadata = current_chunk.metadata.copy() if current_chunk.metadata else {}
            j = i + 1
            
            # Merge with next chunks until we reach minimum size
            while j < len(chunks) and length_function(merged_content) < min_chunk_size:
                next_chunk = chunks[j]
                # Add a separator between merged chunks (preserve original structure)
                merged_content += "\n\n" + next_chunk.page_content
                # Merge metadata (prefer first chunk's metadata, add source info if available)
                if next_chunk.metadata:
                    # Combine metadata, keeping unique keys
                    for key, value in next_chunk.metadata.items():
                        if key not in merged_metadata:
                            merged_metadata[key] = value
                        elif merged_metadata[key] != value:
                            # If values differ, create a list or use the first value
                            # For simplicity, we keep the first value
                            pass
                j += 1
            
            # Create merged document
            merged_doc = Document(
                page_content=merged_content,
                metadata=merged_metadata
            )
            merged.append(merged_doc)
            i = j  # Move to the next unprocessed chunk
        
        return merged

