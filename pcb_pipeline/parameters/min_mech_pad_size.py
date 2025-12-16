from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "min_mech_pad_size.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "min_mech_pad_size_format.md"
)


def build_min_mech_pad_size_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="min_mech_pad_size",
        name="min. Mech pad size (mm)最小机械孔对应的最小焊盘要求",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("min_mech_pad_size",),
        output_format="markdown",
        tags=('holes',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


MIN_MECH_PAD_SIZE_SPEC = ParameterSpec(
    parameter_id="min_mech_pad_size",
    name="min. Mech pad size (mm)最小机械孔对应的最小焊盘要求",
    description="Minimum mechanical pad size in mm",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('holes',),
    keywords=('mm', 'JSON', '焊盘尺寸', 'Mechanical Pad', 'Pad Size', '机械焊盘', 'Minimum Pad', '最小焊盘'),
    predefined_query=[
                "What is the minimum mechanical pad size requirement in millimeters?",
    ],
    component_factory=build_min_mech_pad_size_components,
)
