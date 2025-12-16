from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "layers.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "layers_format.md"
)


def build_layers_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="layers",
        name="Layer",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("layers",),
        output_format="markdown",
        tags=("structure", "stackup"),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


LAYERS_SPEC = ParameterSpec(
    parameter_id="layers",
    name="Layer",
    description="Total number of layers in the PCB stack-up.",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=("layer_count", "layers", "num_layers"),
    tags=("structure", "stackup"),
    keywords=(
        '层数', 'Layer', 'Layer Count', '总层数', '信号层', 'Signal Layer',
        '叠层', 'Stack-up', '叠层结构', '单层', '2层', '4层', '6层', '8层',
        '10层', '12层', '4L', '6L', '8L', '10L', '12L',
        '电源层', 'Power Plane', 'PWR', 'VCC', '地层', 'Ground Plane', 'GND',
        '硬板', '软板', 'Rigid-Flex', '导电层', 'Conductive Layer',
        'PCB层数', '层数要求', 'Board Layers', 'Layer Configuration'
    ),
    predefined_query=[
        "本PCB技术规格书中标明的总层数（layer count）是多少？",
        "What is the total layer count specified in this PCB technical specification sheet?",
        "Please confirm the number of layers used in this PCB design.",
    ],
    component_factory=build_layers_components,
)

