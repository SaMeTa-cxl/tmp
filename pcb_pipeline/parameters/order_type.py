from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "order_type.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "order_type_format.md"
)


def build_order_type_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="order_type",
        name="订单类型",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("order_type",),
        output_format="markdown",
        tags=('order',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


ORDER_TYPE_SPEC = ParameterSpec(
    parameter_id="order_type",
    name="订单类型",
    description="Order type classification",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('order',),
    keywords=('生产', '订单类型', 'Sample', 'JSON', 'Order Type', 'Type', 'Production', '类型', '样品'),
    predefined_query=[
        "What is the order type?",
        "Find information about order type",
        "订单类型是什么？",
    ],
    component_factory=build_order_type_components,
)
