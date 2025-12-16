from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "unit_size.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "unit_size_format.md"
)


def build_unit_size_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="unit_size",
        name="unit size (mm)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("unit_size",),
        output_format="markdown",
        tags=('dimensions',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


UNIT_SIZE_SPEC = ParameterSpec(
    parameter_id="unit_size",
    name="unit size (mm)",
    description="Unit size in mm",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('dimensions',),
    keywords=(
        'Unit Size', 'Board Size', 
        '单板尺寸', 'L×W', 'Length × Width', '长×宽', '长宽', 'Dx', 'Dy', 'Outline', 'Matrix', 'dimensions'
    ),
    predefined_query=[
                "unit size (mm)是多少",
    ],
    component_factory=build_unit_size_components,
)
