from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "copper_foil_type.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "copper_foil_type_format.md"
)


def build_copper_foil_type_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="copper_foil_type",
        name="铜箔类型",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("copper_foil_type",),
        output_format="markdown",
        tags=('materials',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


COPPER_FOIL_TYPE_SPEC = ParameterSpec(
    parameter_id="copper_foil_type",
    name="铜箔类型",
    description="Copper foil type",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('materials',),
    keywords=('Foil Type', 'oz', 'Copper', 'Copper Foil', 'JSON', '铜箔类型', '盎司', '铜', '箔类型', '铜箔'),
    predefined_query=[
                "What is the copper foil type?",
        "Find information about copper foil type",
        "铜箔类型是什么？",
    ],
    component_factory=build_copper_foil_type_components,
)
