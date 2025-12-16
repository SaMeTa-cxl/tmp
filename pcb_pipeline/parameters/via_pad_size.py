from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "via_pad_size.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "via_pad_size_format.md"
)


def build_via_pad_size_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="via_pad_size",
        name="Via Pad size (um)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("via_pad_size",),
        output_format="markdown",
        tags=('holes', 'vias'),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


VIA_PAD_SIZE_SPEC = ParameterSpec(
    parameter_id="via_pad_size",
    name="Via Pad size (um)",
    description="Via pad size in um",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('holes', 'vias'),
    keywords=('过孔焊盘', '孔焊', 'um', 'Via', 'PCB', '焊盘尺寸', 'Pad Size', '板层', 'Via Pad', 'HDI'),
    predefined_query=[
        "Via Pad size (um)是多少？",
    ],
    component_factory=build_via_pad_size_components,
)
