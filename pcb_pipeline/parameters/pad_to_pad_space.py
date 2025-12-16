from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "pad_to_pad_space.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "pad_to_pad_space_format.md"
)


def build_pad_to_pad_space_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="pad_to_pad_space",
        name="PAD to PAD space (um)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("pad_to_pad_space",),
        output_format="markdown",
        tags=('routing',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


PAD_TO_PAD_SPACE_SPEC = ParameterSpec(
    parameter_id="pad_to_pad_space",
    name="PAD to PAD space (um)",
    description="PAD to PAD space in um",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('routing',),
    keywords=('焊盘到焊盘', '焊盘间距', 'um', '微米', 'JSON', 'Pad Space', 'PAD', 'PAD to PAD'),
    predefined_query=[
                "焊盘与焊盘之间的最小距离是多少？"
    ],
    component_factory=build_pad_to_pad_space_components,
)
