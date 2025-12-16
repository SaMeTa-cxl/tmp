from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "npth_hole_to_copper_spacing.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "npth_hole_to_copper_spacing_format.md"
)


def build_npth_hole_to_copper_spacing_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="npth_hole_to_copper_spacing",
        name="NPTH孔到铜间距(um)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("npth_hole_to_copper_spacing",),
        output_format="markdown",
        tags=('holes',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


NPTH_HOLE_TO_COPPER_SPACING_SPEC = ParameterSpec(
    parameter_id="npth_hole_to_copper_spacing",
    name="NPTH孔到铜间距(um)",
    description="NPTH hole to copper spacing in um",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('holes',),
    keywords=('间距', 'Spacing', 'NPTH', 'NPTH孔到铜间距', 'um', '铜层', '孔到铜', '层铜厚', '非金属化孔', '层铜层'),
    predefined_query=[
                "非镀铜通孔（NPTH）边缘至铜层的距离是多少",
    ],
    component_factory=build_npth_hole_to_copper_spacing_components,
)
