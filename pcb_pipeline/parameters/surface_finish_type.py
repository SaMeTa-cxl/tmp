from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "surface_finish_type.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "surface_finish_type_format.md"
)


def build_surface_finish_type_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="surface_finish_type",
        name="表面处理类型",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("surface_finish_type",),
        output_format="markdown",
        tags=('materials',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


SURFACE_FINISH_TYPE_SPEC = ParameterSpec(
    parameter_id="surface_finish_type",
    name="表面处理类型",
    description="Surface treatment/finish type",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('materials',),
    keywords=('ENEPIG', '喷锡', '铜焊', '铜层', '沉金', 'OSP', '化学镀钯浸金', '表面处理类型', 'ENIG', '表面处理'),
    predefined_query=[
                "表面处理类型的值是什么？",
    ],
    component_factory=build_surface_finish_type_components,
)
