from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "vippo.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "vippo_format.md"
)


def build_vippo_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="vippo",
        name="VIPPO",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("vippo",),
        output_format="markdown",
        tags=('manufacturing',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


VIPPO_SPEC = ParameterSpec(
    parameter_id="vippo",
    name="VIPPO",
    description="VIPPO (Via in Pad Plated Over)",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('manufacturing',),
    keywords=(
        'VIPPO', 'Via in Pad Plated Over', '盲埋孔盘中孔', '盘中孔',
        'Via in Pad', 'Via-in-Pad', 'HDI', '高密度互连',
        'BGA', 'Ball Grid Array', '球栅阵列', '精细间距',
        'Laser Drill', '激光钻孔', 'Plating Fill', '电镀填充',
        'Resin Fill', '树脂填充', 'Microvia', '微孔',
        'Blind Via', '盲孔', 'Buried Via', '埋孔'
    ),
    predefined_query=[
                "What is the vippo?",
        "Find information about vippo",
        "VIPPO是什么？",
    ],
    component_factory=build_vippo_components,
)
