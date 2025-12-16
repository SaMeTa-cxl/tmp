from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "min_mech_drill_size.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "min_mech_drill_size_format.md"
)


def build_min_mech_drill_size_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="min_mech_drill_size",
        name="min. Mech drill size (mm)最小机械孔",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("min_mech_drill_size",),
        output_format="markdown",
        tags=('holes',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


MIN_MECH_DRILL_SIZE_SPEC = ParameterSpec(
    parameter_id="min_mech_drill_size",
    name="min. Mech drill size (mm)最小机械孔",
    description="Minimum mechanical drill size in mm",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('holes',),
    keywords=('mm', 'mil', 'JSON', 'Drill Size', '孔尺寸', '机械钻孔', '钻孔尺寸', 'Mechanical Drill', 'Hole Size'),
    predefined_query=[
                '根据这份项目规格书，允许的最小机械孔尺寸是多少毫米？'
    ],
    component_factory=build_min_mech_drill_size_components,
)
