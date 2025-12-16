from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "set_size.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "set_size_format.md"
)


def build_set_size_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="set_size",
        name="set size (mm)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("set_size",),
        output_format="markdown",
        tags=('dimensions',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


SET_SIZE_SPEC = ParameterSpec(
    parameter_id="set_size",
    name="set size (mm)",
    description="Set size in mm",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('dimensions',),
    keywords=('Panel Size', 'mm', '拼', 'JSON', '毫米', '拼版尺寸', 'set size', 'Set Size', 'Set', '拼板尺寸'),
    predefined_query=[
        "set size（拼板长宽尺寸）是多少?",
    ],
    component_factory=build_set_size_components,
)
