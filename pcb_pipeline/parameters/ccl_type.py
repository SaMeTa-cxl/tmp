from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "ccl_type.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "ccl_type_format.md"
)


def build_ccl_type_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="ccl_type",
        name="CCL(硬板材料)类型",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("ccl_type",),
        output_format="markdown",
        tags=('materials',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


CCL_TYPE_SPEC = ParameterSpec(
    parameter_id="ccl_type",
    name="CCL(硬板材料)类型",
    description="CCL (rigid board material) type",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('materials',),
    keywords=('覆铜板', 'Substrate', 'CCL', '基材', 'FR4', 'CCL类型', '材料', 'Copper Clad Laminate', 'JSON', '板材料'),
    predefined_query=[
                "What is the ccl type?",
        "Find information about ccl type",
        "CCL(硬板材料)类型是什么？",
    ],
    component_factory=build_ccl_type_components,
)
