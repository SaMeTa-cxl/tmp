from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "order_price_type.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "order_price_type_format.md"
)


def build_order_price_type_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="order_price_type",
        name="订单价格类型",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("order_price_type",),
        output_format="markdown",
        tags=('order',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


ORDER_PRICE_TYPE_SPEC = ParameterSpec(
    parameter_id="order_price_type",
    name="订单价格类型",
    description="Order price type classification",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('order',),
    keywords=('订单价格类型', '货币', 'Price Type', 'JSON', 'Currency', '美元', 'USD', 'RMB', '人民币', '价格类型'),
    predefined_query=[
                "What is the order price type?",
        "Find information about order price type",
        "订单价格类型是什么？",
    ],
    component_factory=build_order_price_type_components,
)
