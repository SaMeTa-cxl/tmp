from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "customer_pn.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "customer_pn_format.md"
)


def build_customer_pn_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="customer_pn",
        name="Customer P/N",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("customer_pn",),
        output_format="markdown",
        tags=('order',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


CUSTOMER_PN_SPEC = ParameterSpec(
    parameter_id="customer_pn",
    name="Customer P/N",
    description="Customer part number",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('order',),
    keywords=('dwg no', 'board name', 'customer name', 'primary PCB identifier', '客户编号/零件号', 'DRAWING NUMBER'),
    predefined_query=[
        "Customer P/N是什么？",
    ],
    component_factory=build_customer_pn_components,
)
