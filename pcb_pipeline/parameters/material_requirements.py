from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "material_requirements.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "material_requirements_format.md"
)


def build_material_requirements_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="material_requirements",
        name="Material要求",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("material_requirements",),
        output_format="markdown",
        tags=('materials',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


MATERIAL_REQUIREMENTS_SPEC = ParameterSpec(
    parameter_id="material_requirements",
    name="Material要求",
    description="Material requirements specification",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('materials',),
    keywords=('无卤', 'Substrate', '材料', '基材', 'FR4', 'Material', 'Lead-Free', '无铅', 'Material要求', 'CTI'),
    predefined_query=[
                "PCB基材材料要求？",
    ],
    component_factory=build_material_requirements_components,
)
