from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "outline_tolerance.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "outline_tolerance_format.md"
)


def build_outline_tolerance_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="outline_tolerance",
        name="外形公差",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("outline_tolerance",),
        output_format="markdown",
        tags=('dimensions',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


OUTLINE_TOLERANCE_SPEC = ParameterSpec(
    parameter_id="outline_tolerance",
    name="外形公差",
    description="Outline tolerance specification",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('dimensions',),
    keywords=(
        '外形公差', 'Outline Tolerance', '外形尺寸偏差', '轮廓公差', '外形尺寸',
        '板边公差', 'Dimension Tolerance', 'Profile Tolerance', '轮廓偏差',
        '板边', '外形', '尺寸公差', '长度公差', '宽度公差', '正负公差',
        '±公差', 'Outline Dimension', 'Board Outline', 'PCB Outline',
        '外形精度', '尺寸偏差', '轮廓精度', 'Tolerance', '公差'
    ),
    predefined_query=[
                "PCB外形公差的具体要求是什么？请提供长度和宽度的允许偏差值，包括正负公差和单位（毫米或密尔）。",
    ],
    component_factory=build_outline_tolerance_components,
)
