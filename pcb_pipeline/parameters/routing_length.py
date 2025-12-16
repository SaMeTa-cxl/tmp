from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "routing_length.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "routing_length_format.md"
)


def build_routing_length_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="routing_length",
        name="锣程(m/panel)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("routing_length",),
        output_format="markdown",
        tags=('manufacturing',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


ROUTING_LENGTH_SPEC = ParameterSpec(
    parameter_id="routing_length",
    name="锣程(m/panel)",
    description="Routing length in m/panel",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('manufacturing',),
    keywords=('mm', '走线长度', 'Routing Length', '锣程', 'JSON', '毫米', 'Trace Length', '线路长度'),
    predefined_query=[
                "What is the routing length?",
        "Find information about routing length",
        "锣程(m/panel)是什么？",
    ],
    component_factory=build_routing_length_components,
)
