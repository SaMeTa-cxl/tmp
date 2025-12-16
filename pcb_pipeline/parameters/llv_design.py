from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "llv_design.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "llv_design_format.md"
)


def build_llv_design_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="llv_design",
        name="LLV设计",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("llv_design",),
        output_format="markdown",
        tags=('design',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


LLV_DESIGN_SPEC = ParameterSpec(
    parameter_id="llv_design",
    name="LLV设计",
    description="LLV design specification",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('design',),
    keywords=('低损耗过孔', 'Low Loss Via', '过孔设计', 'Via Design', 'JSON', 'LLV', 'LLV设计'),
    predefined_query=[
                "What is the llv design?",
        "Find information about llv design",
        "LLV设计是什么？",
    ],
    component_factory=build_llv_design_components,
)
