from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "structure.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "structure_format.md"
)


def build_structure_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="structure",
        name="Structure",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("structure",),
        output_format="markdown",
        tags=('structure',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


STRUCTURE_SPEC = ParameterSpec(
    parameter_id="structure",
    name="Structure",
    description="PCB structure type",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('structure',),
    keywords=(
        'PCB结构', 'Structure', '通孔', 'Through-Hole', 'HDI', '高密度互连',
        '一阶HDI', '二阶HDI', '三阶HDI', '四阶HDI', '五阶HDI', '六阶HDI',
        'Anylayer', '任意层互连', '盲孔', 'Blind Via', '埋孔', 'Buried Via',
        '激光孔', '激光钻孔', 'Laser Drill', 'Microvia', '微孔',
        '机械钻孔', '通孔板', '层间连接', '互连结构', 'High Density Interconnect'
    ),
    predefined_query=[
        "你的任务：基于上下文识别PCB板结构分类。可选：通孔、一阶HDI、二阶HDI、三阶HDI、四阶HDI、五阶HDI、六阶HDI、Anylayer。如无匹配输出“无”。必须引用原文依据。注：通孔=顶层到底层的贯穿孔。",
    ],
    component_factory=build_structure_components,
)
