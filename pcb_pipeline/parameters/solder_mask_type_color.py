from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "solder_mask_type_color.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "solder_mask_type_color_format.md"
)


def build_solder_mask_type_color_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="solder_mask_type_color",
        name="绿油类型或颜色要求",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("solder_mask_type_color",),
        output_format="markdown",
        tags=('materials',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


SOLDER_MASK_TYPE_COLOR_SPEC = ParameterSpec(
    parameter_id="solder_mask_type_color",
    name="绿油类型或颜色要求",
    description="Solder mask type or color requirements",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('materials',),
    keywords=('绿油类型或颜色要求', 'LPI', 'Green', '绿色', '颜色', 'JSON', 'Solder Resist', '防焊', 'Color', 'Solder Mask'),
    predefined_query=[
                "Which types of green oil (also known as solder mask) are included in the document, and what are their corresponding color requirements?",
    ],
    component_factory=build_solder_mask_type_color_components,
)
