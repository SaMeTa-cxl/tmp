from __future__ import annotations

from ..components import build_compression_component
from ..core.pipeline import Pipeline


def build_compression_stage_pipeline(
    parameter_id: str | None = None,
    prompt_version: str = "latest",
) -> Pipeline:
    """
    Stage 3: Compression Pipeline.

    Compresses retrieved evidence into summaries and snippets using parameter-specific prompts.
    This stage is run per parameter after retrieval.

    Args:
        parameter_id: Optional parameter ID for loading parameter-specific prompt.
        prompt_version: Prompt version to use (default: "latest").
    """
    return Pipeline.from_components(
        name="compression_stage_pipeline",
        components=[build_compression_component(parameter_id, prompt_version)],
    )


__all__ = ["build_compression_stage_pipeline"]

