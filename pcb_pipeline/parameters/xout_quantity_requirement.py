from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "xout_quantity_requirement.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "xout_quantity_requirement_format.md"
)


def build_xout_quantity_requirement_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="xout_quantity_requirement",
        name="X-out数量/报废要求",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("xout_quantity_requirement",),
        output_format="markdown",
        tags=('quality',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


XOUT_QUANTITY_REQUIREMENT_SPEC = ParameterSpec(
    parameter_id="xout_quantity_requirement",
    name="X-out数量/报废要求",
    description="X-out quantity and scrap requirements",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('quality',),
    keywords=('废品', 'JSON', 'Quantity', 'Scrap', '数量', '报废', '要求', 'Requirement', 'X-out'),
    predefined_query=[
                "What is the x-out quantity/scrap requirements?",
        "Find information about x-out quantity/scrap requirements",
        "X-out数量/报废要求是什么？",
    ],
    component_factory=build_xout_quantity_requirement_components,
)
