from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "outer_copper_thickness.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "outer_copper_thickness_format.md"
)


def build_outer_copper_thickness_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="outer_copper_thickness",
        name="Outer copper thickness (um)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("outer_copper_thickness",),
        output_format="markdown",
        tags=('routing',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


OUTER_COPPER_THICKNESS_SPEC = ParameterSpec(
    parameter_id="outer_copper_thickness",
    name="Outer copper thickness (um)",
    description="Outer copper thickness in um",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('routing',),
    keywords=(
        '外层铜厚', 'Outer Copper Thickness', 'External Copper Thickness',
        '外层完成铜厚', 'Outer Finished Copper Thickness', '外层基铜厚度',
        '基铜厚度', 'Base Copper Thickness', 'Finished Copper Thickness',
        '成品铜厚', '1oz', '2oz', '3oz', '35um', '70um', '105um',
        '盎司', 'oz', '微米', 'um', 'Copper Foil', '铜箔', '外层',
        'Top Layer', 'Bottom Layer', '顶层', '底层', 'Outer Layer'
    ),
    predefined_query=[
                "outer copper thickness(um)是多少",
    ],
    component_factory=build_outer_copper_thickness_components,
)
