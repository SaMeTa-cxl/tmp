from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "unit_per_set.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "unit_per_set_format.md"
)


def build_unit_per_set_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="unit_per_set",
        name="unit/set",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("unit_per_set",),
        output_format="markdown",
        tags=('dimensions',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


UNIT_PER_SET_SPEC = ParameterSpec(
    parameter_id="unit_per_set",
    name="unit/set",
    description="Number of units per set",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('dimensions',),
    keywords=(
        '每拼单元数', 'Units Per Set', 'unit/set', '每套单元数',
        'Nup', '1up', '2up', '4up', '6up', '8up', '12up',
        '矩阵', 'Matrix', 'Panel Matrix', '拼板矩阵', '拼板数量',
        'aX×bY', 'X×Y', '列×行', 'Units per Panel', 'Panel Units',
        '拼板单元数', '每拼数量', 'Array', '拼板阵列'
    ),
    predefined_query=[
                "请找出unit/set，即每块板单元数",
    ],
    component_factory=build_unit_per_set_components,
)
