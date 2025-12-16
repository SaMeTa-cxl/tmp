from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "board_warpage.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "board_warpage_format.md"
)


def build_board_warpage_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="board_warpage",
        name="板翘曲",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("board_warpage",),
        output_format="markdown",
        tags=('structure',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


BOARD_WARPAGE_SPEC = ParameterSpec(
    parameter_id="board_warpage",
    name="板翘曲",
    description="Board warpage specification",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('structure',),
    keywords=('翘曲', 'Board Warpage', '板翘曲', 'Warpage', '平整度', '弯曲', 'Twist', 'JSON', 'Flatness', '扭曲'),
    predefined_query=[
                "What is the maximum allowable warp and twist for the board?",
    ],
    component_factory=build_board_warpage_components,
)
