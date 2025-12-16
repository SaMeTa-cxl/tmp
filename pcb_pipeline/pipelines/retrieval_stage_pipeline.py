from __future__ import annotations

from ..components import build_retrieval_component
from ..core.pipeline import Pipeline


def build_retrieval_stage_pipeline() -> Pipeline:
    """
    Stage 2: Retrieval Pipeline.

    Performs hybrid retrieval (BM25 + Chroma) for a given query.
    This stage is run per parameter to fetch relevant context.
    """
    return Pipeline.from_components(
        name="retrieval_stage_pipeline",
        components=[build_retrieval_component()],
    )


__all__ = ["build_retrieval_stage_pipeline"]

