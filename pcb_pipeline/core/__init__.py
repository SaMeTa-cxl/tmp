"""
Core abstractions for the PCB pipeline.

Provides Pipeline, Component, Node, and ExecutionContext as the foundation
for building parameter extraction workflows.
"""

from .component import Component
from .context import ExecutionContext
from .exceptions import (
    ComponentExecutionError,
    ConfigurationError,
    NodeExecutionError,
    PipelineError,
    RetrievalError,
    ValidationError,
)
from .node import Node
from .pipeline import Pipeline, PipelineResult

__all__ = [
    "Component",
    "ExecutionContext",
    "Node",
    "Pipeline",
    "PipelineResult",
    "PipelineError",
    "NodeExecutionError",
    "ComponentExecutionError",
    "ConfigurationError",
    "ValidationError",
    "RetrievalError",
]

