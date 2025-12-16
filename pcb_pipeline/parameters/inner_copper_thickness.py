from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "inner_copper_thickness.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "inner_copper_thickness_format.md"
)


def build_inner_copper_thickness_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="inner_copper_thickness",
        name="Inner copper thickness (um)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("inner_copper_thickness",),
        output_format="markdown",
        tags=('routing',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


INNER_COPPER_THICKNESS_SPEC = ParameterSpec(
    parameter_id="inner_copper_thickness",
    name="Inner copper thickness (um)",
    description="Inner copper thickness in um",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('routing',),
    keywords=(
        '内层铜厚', 'Inner Copper Thickness', 'Internal Copper Thickness',
        '内层完成铜厚', 'Inner Finished Copper Thickness', '内部铜箔厚度',
        'Inner Cu thickness', 'Inner copper foil thickness', '铜基厚度',
        '完成铜厚', 'Base Copper Thickness', 'Finished Copper Thickness',
        '成品铜厚', '1oz', '2oz', '3oz', '0.5oz', '1/2oz', '35um', '70um',
        '17.5um', '105um', '盎司', 'oz', '微米', 'um', 'Copper Foil', '铜箔',
        '内层', 'Inner Layer', '内部层', 'Internal Layer'
    ),
    predefined_query=[
                "Inner copper thickness的值是什么？",
    ],
    component_factory=build_inner_copper_thickness_components,
)
