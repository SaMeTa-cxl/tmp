from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "pth_hole_to_copper_spacing.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "pth_hole_to_copper_spacing_format.md"
)


def build_pth_hole_to_copper_spacing_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="pth_hole_to_copper_spacing",
        name="PTH孔到铜间距(um)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("pth_hole_to_copper_spacing",),
        output_format="markdown",
        tags=('holes',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


PTH_HOLE_TO_COPPER_SPACING_SPEC = ParameterSpec(
    parameter_id="pth_hole_to_copper_spacing",
    name="PTH孔到铜间距(um)",
    description="PTH hole to copper spacing in um",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('holes',),
    keywords=('通孔', '间距', 'Spacing', 'um', '孔到铜', 'JSON', 'PTH', 'PTH孔到铜间距', 'Hole to Copper'),
    predefined_query=[
                "What is the pth hole to copper spacing?",
        "Find information about pth hole to copper spacing",
        "PTH孔到铜间距(um)是什么？",
    ],
    component_factory=build_pth_hole_to_copper_spacing_components,
)
