from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "board_thickness_tolerance.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "board_thickness_tolerance_format.md"
)


def build_board_thickness_tolerance_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="board_thickness_tolerance",
        name="板厚及公差(mm)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("board_thickness_tolerance",),
        output_format="markdown",
        tags=('structure',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


BOARD_THICKNESS_TOLERANCE_SPEC = ParameterSpec(
    parameter_id="board_thickness_tolerance",
    name="板厚及公差(mm)",
    description="Board thickness and tolerance in mm",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('structure',),
    keywords=('公差', '板厚及公差', 'Thickness', 'mm', '成品板厚', '板厚', 'Finished Thickness', 'Board Thickness', '厚度', 'Tolerance'),
    predefined_query=[
                "该PCB项目的成品板厚是多少毫米？公差范围是多少？请提供总厚度及其允许偏差值",
    ],
    component_factory=build_board_thickness_tolerance_components,
)
