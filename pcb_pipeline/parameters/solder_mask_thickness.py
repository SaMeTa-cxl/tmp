from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "solder_mask_thickness.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "solder_mask_thickness_format.md"
)


def build_solder_mask_thickness_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="solder_mask_thickness",
        name="绿油厚度(um)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("solder_mask_thickness",),
        output_format="markdown",
        tags=('materials',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


SOLDER_MASK_THICKNESS_SPEC = ParameterSpec(
    parameter_id="solder_mask_thickness",
    name="绿油厚度(um)",
    description="Solder mask thickness in um",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('materials',),
    keywords=('um', 'mil', 'JSON', '绿油厚度', 'Solder Resist', '阻焊厚度', 'Mask Thickness', 'Solder Mask', '阻焊'),
    predefined_query=[
                "What's the parameter value of green oil (solder mask, solder) thickness (um)?",
    ],
    component_factory=build_solder_mask_thickness_components,
)
