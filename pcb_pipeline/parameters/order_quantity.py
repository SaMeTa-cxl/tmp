from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "order_quantity.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "order_quantity_format.md"
)


def build_order_quantity_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="order_quantity",
        name="订单数量",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("order_quantity",),
        output_format="markdown",
        tags=('order',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


ORDER_QUANTITY_SPEC = ParameterSpec(
    parameter_id="order_quantity",
    name="订单数量",
    description="Total order quantity",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('order',),
    keywords=('Qty', 'PCS', 'Order Quantity', 'JSON', 'Quantity', '数量', '订单数量', '件'),
    predefined_query=[
                "What is the order quantity?",
        "Find information about order quantity",
        "订单数量是什么？",
    ],
    component_factory=build_order_quantity_components,
)
