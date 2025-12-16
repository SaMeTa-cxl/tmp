from __future__ import annotations

from ..components import build_format_conversion_component
from ..core.pipeline import Pipeline


def build_format_stage_pipeline(
    parameter_id: str | None = None,
    prompt_version: str = "latest",
) -> Pipeline:
    """
    Stage 4: Format Conversion Pipeline.

    Converts extracted parameter data into structured output formats (JSON, Markdown, etc.)
    using parameter-specific format prompts.
    This stage is run per parameter after compression.

    Args:
        parameter_id: Optional parameter ID for loading parameter-specific format prompt.
        prompt_version: Prompt version to use (default: "latest").
    """
    return Pipeline.from_components(
        name="format_stage_pipeline",
        components=[build_format_conversion_component(parameter_id, prompt_version)],
    )


__all__ = ["build_format_stage_pipeline"]

