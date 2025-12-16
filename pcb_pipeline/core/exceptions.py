"""
Custom exceptions for PCB pipeline.

Provides domain-specific exceptions for better error handling and debugging.
"""

from __future__ import annotations


class PipelineError(Exception):
    """Base exception for all pipeline-related errors."""

    pass


class NodeExecutionError(PipelineError):
    """Raised when a node fails to execute."""

    def __init__(self, node_name: str, message: str, original_error: Exception | None = None) -> None:
        self.node_name = node_name
        self.original_error = original_error
        super().__init__(f"Node '{node_name}' failed: {message}")


class ComponentExecutionError(PipelineError):
    """Raised when a component fails to execute."""

    def __init__(self, component_name: str, message: str, original_error: Exception | None = None) -> None:
        self.component_name = component_name
        self.original_error = original_error
        super().__init__(f"Component '{component_name}' failed: {message}")


class ConfigurationError(PipelineError):
    """Raised when there's a configuration issue."""

    pass


class ValidationError(PipelineError):
    """Raised when input validation fails."""

    pass


class RetrievalError(PipelineError):
    """Raised when retrieval operations fail."""

    pass

