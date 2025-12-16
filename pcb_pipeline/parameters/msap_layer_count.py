from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "msap_layer_count.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "msap_layer_count_format.md"
)


def build_msap_layer_count_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="msap_layer_count",
        name="mSAP layer 层数",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("msap_layer_count",),
        output_format="markdown",
        tags=('structure',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


MSAP_LAYER_COUNT_SPEC = ParameterSpec(
    parameter_id="msap_layer_count",
    name="mSAP layer 层数",
    description="mSAP layer count",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('structure',),
    keywords=('改良半加成法', '层数', 'MSAP', 'JSON', 'Layer Count'),
    predefined_query=[
                "What is the msap layer count?",
        "Find information about msap layer count",
        "mSAP layer 层数是什么？",
    ],
    component_factory=build_msap_layer_count_components,
)
