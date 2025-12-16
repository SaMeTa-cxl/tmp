from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "backdrill.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "backdrill_format.md"
)


def build_backdrill_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="backdrill",
        name="Backdrill",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("backdrill",),
        output_format="markdown",
        tags=('manufacturing',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


BACKDRILL_SPEC = ParameterSpec(
    parameter_id="backdrill",
    name="Backdrill",
    description="Backdrill specification",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('manufacturing',),
    keywords=('沉头孔', 'Counterbore', '背钻', 'Backdrill', 'JSON', '控深钻'),
    predefined_query=[
                "What is the backdrill?",
        "Find information about backdrill",
        "Backdrill是什么？",
    ],
    component_factory=build_backdrill_components,
)
