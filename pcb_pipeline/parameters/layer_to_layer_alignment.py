from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "layer_to_layer_alignment.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "layer_to_layer_alignment_format.md"
)


def build_layer_to_layer_alignment_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="layer_to_layer_alignment",
        name="层间对准度要求",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("layer_to_layer_alignment",),
        output_format="markdown",
        tags=('quality',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


LAYER_TO_LAYER_ALIGNMENT_SPEC = ParameterSpec(
    parameter_id="layer_to_layer_alignment",
    name="层间对准度要求",
    description="Layer-to-layer alignment requirements",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('quality',),
    keywords=('um', 'Alignment', 'Registration', 'JSON', '套准', '层间对准度要求', '层间对位', '对位', 'Layer Alignment'),
    predefined_query=[
                "What is the layer-to-layer alignment?",
        "Find information about layer-to-layer alignment",
        "层间对准度要求是什么？",
    ],
    component_factory=build_layer_to_layer_alignment_components,
)
