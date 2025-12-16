from __future__ import annotations

from ..components import build_knowledge_component
from ..core.pipeline import Pipeline


def build_knowledge_stage_pipeline() -> Pipeline:
    """
    Stage 1: Knowledge Base Construction Pipeline.

    Ingests markdown documents and builds a vector store for retrieval.
    This stage is typically run once per document corpus, not per parameter.
    """
    return Pipeline.from_components(
        name="knowledge_stage_pipeline",
        components=[build_knowledge_component()],
    )


__all__ = ["build_knowledge_stage_pipeline"]

