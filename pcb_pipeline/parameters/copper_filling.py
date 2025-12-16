from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "copper_filling.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "copper_filling_format.md"
)


def build_copper_filling_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="copper_filling",
        name="Copper filling",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("copper_filling",),
        output_format="markdown",
        tags=('manufacturing',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


COPPER_FILLING_SPEC = ParameterSpec(
    parameter_id="copper_filling",
    name="Copper filling",
    description="Copper filling specification",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('manufacturing',),
    keywords=('Via Filling', 'JSON', '铜填充', '孔填充', 'Filled Via', '填孔', 'Copper Filling'),
    predefined_query=[
                "What is the copper filling?",
        "Find information about copper filling",
        "Copper filling是什么？",
    ],
    component_factory=build_copper_filling_components,
)
