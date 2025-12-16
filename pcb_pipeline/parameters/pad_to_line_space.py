from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "pad_to_line_space.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "pad_to_line_space_format.md"
)


def build_pad_to_line_space_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="pad_to_line_space",
        name="PAD to Line space (um)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("pad_to_line_space",),
        output_format="markdown",
        tags=('routing',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


PAD_TO_LINE_SPACE_SPEC = ParameterSpec(
    parameter_id="pad_to_line_space",
    name="PAD to Line space (um)",
    description="PAD to Line space in um",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('routing',),
    keywords=('焊盘间距', '层号', 'PAD to Line', '焊盘到线', 'um', '微米', 'Pad Space', 'PAD'),
    predefined_query=[
                "PAD to Line space(um)是多少？若有多个值，请列出所有值及对应的层数。",
    ],
    component_factory=build_pad_to_line_space_components,
)
