from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "character_type.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "character_type_format.md"
)


def build_character_type_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="character_type",
        name="字符类型",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("character_type",),
        output_format="markdown",
        tags=('materials',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


CHARACTER_TYPE_SPEC = ParameterSpec(
    parameter_id="character_type",
    name="字符类型",
    description="Character type / Legend type",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('materials',),
    keywords=(
        '字符类型', '字符颜色', '丝印', 'Silkscreen', '文字', '字符',
        '非导电环氧树脂油墨', 'Non-Conductive Epoxy Ink', '感光油墨',
        '单面印刷', '双面印刷', '字符编码', 'ASCII', 'Unicode',
        '白色', '黑色', '黄色', 'Legend', 'Marking', 'Epoxy Ink'
    ),
    predefined_query=[
        "字符类型是什么？",
    ],
    component_factory=build_character_type_components,
)
