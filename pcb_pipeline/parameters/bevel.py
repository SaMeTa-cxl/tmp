from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "bevel.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "bevel_format.md"
)


def build_bevel_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="bevel",
        name="斜边",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("bevel",),
        output_format="markdown",
        tags=('manufacturing',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


BEVEL_SPEC = ParameterSpec(
    parameter_id="bevel",
    name="斜边",
    description="Bevel specification",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('manufacturing',),
    keywords=('Chamfer', 'Edge Bevel', 'Bevel', '板边斜角', '倒角', 'JSON', '斜边'),
    predefined_query=[
                "What is the bevel?",
        "Find information about bevel",
        "斜边是什么？",
    ],
    component_factory=build_bevel_components,
)
