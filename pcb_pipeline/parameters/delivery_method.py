from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "delivery_method.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "delivery_method_format.md"
)


def build_delivery_method_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="delivery_method",
        name="交货方式",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("delivery_method",),
        output_format="markdown",
        tags=('order',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


DELIVERY_METHOD_SPEC = ParameterSpec(
    parameter_id="delivery_method",
    name="交货方式",
    description="Delivery method specification",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('order',),
    keywords=('Delivery Method', 'JSON', 'Shipping', '运输', 'Delivery', '交货', '交货方式'),
    predefined_query=[
                "What is the delivery method?",
        "Find information about delivery method",
        "交货方式是什么？",
    ],
    component_factory=build_delivery_method_components,
)
