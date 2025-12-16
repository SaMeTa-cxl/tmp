"""
PCB parameter extraction pipeline package.

Exposes helper factories for building pipelines that can be used by the
FastAPI service defined in ``main.py``.
"""

from .core.pipeline import Pipeline, PipelineResult
from .core.exceptions import (
    ComponentExecutionError,
    ConfigurationError,
    NodeExecutionError,
    PipelineError,
    RetrievalError,
    ValidationError,
)
from .pipelines import build_pcb_parameter_extraction_pipeline

__all__ = [
    "Pipeline",
    "PipelineResult",
    "PipelineError",
    "NodeExecutionError",
    "ComponentExecutionError",
    "ConfigurationError",
    "ValidationError",
    "RetrievalError",
    "build_pcb_parameter_extraction_pipeline",
]

