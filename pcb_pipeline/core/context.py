from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict


@dataclass(slots=True, frozen=False)
class ExecutionContext:
    """
    Carries data as it flows through the pipeline.
    
    This is designed to be immutable in practice - update() returns a new instance
    to ensure data integrity throughout the pipeline execution.
    
    Attributes:
        metadata: Immutable metadata about the execution (design_id, timestamps, etc.)
        payload: Mutable data that flows through the pipeline (documents, results, etc.)
    """

    metadata: Dict[str, Any] = field(default_factory=dict)
    payload: Dict[str, Any] = field(default_factory=dict)

    def update(self, **payload_updates: Any) -> "ExecutionContext":
        """
        Return a new context with merged payload data.
        
        This method creates a new ExecutionContext instance to maintain immutability.
        Metadata is preserved from the original context.
        
        Args:
            **payload_updates: Key-value pairs to merge into the payload.
            
        Returns:
            New ExecutionContext with updated payload.
        """
        merged = {**self.payload, **payload_updates}
        return ExecutionContext(metadata=dict(self.metadata), payload=merged)

    def update_metadata(self, **metadata_updates: Any) -> "ExecutionContext":
        """
        Return a new context with merged metadata.
        
        Args:
            **metadata_updates: Key-value pairs to merge into the metadata.
            
        Returns:
            New ExecutionContext with updated metadata.
        """
        merged_metadata = {**self.metadata, **metadata_updates}
        return ExecutionContext(metadata=merged_metadata, payload=dict(self.payload))

    def get(self, key: str, default: Any = None) -> Any:
        """Get a value from payload, with optional default."""
        return self.payload.get(key, default)

    def has(self, key: str) -> bool:
        """Check if a key exists in payload."""
        return key in self.payload

    def require(self, key: str, error_message: str | None = None) -> Any:
        """
        Get a value from payload, raising an error if not found.
        
        Args:
            key: Key to retrieve from payload.
            error_message: Custom error message. If None, uses default.
            
        Returns:
            Value from payload.
            
        Raises:
            ValueError: If key is not found in payload.
        """
        if key not in self.payload:
            msg = error_message or f"Required key '{key}' not found in payload"
            raise ValueError(msg)
        return self.payload[key]
