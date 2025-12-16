from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "line_to_line_space.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "line_to_line_space_format.md"
)


def build_line_to_line_space_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="line_to_line_space",
        name="Line to Line space (um)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("line_to_line_space",),
        output_format="markdown",
        tags=('routing',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


LINE_TO_LINE_SPACE_SPEC = ParameterSpec(
    parameter_id="line_to_line_space",
    name="Line to Line space (um)",
    description="Line to Line space in um",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('routing',),
    keywords=('Line to Line', '号层', 'um', '走线间距', 'TRACEWIDTH', '线距', 'Trace Spacing', '线到线', 'Line Space', 'SEPARATION'),
    predefined_query=[
                "Line to Line space(um)是多少?",
    ],
    component_factory=build_line_to_line_space_components,
)
