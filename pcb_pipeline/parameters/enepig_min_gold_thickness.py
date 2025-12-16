from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "enepig_min_gold_thickness.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "enepig_min_gold_thickness_format.md"
)


def build_enepig_min_gold_thickness_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="enepig_min_gold_thickness",
        name="ENEPIG最小金厚(um)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("enepig_min_gold_thickness",),
        output_format="markdown",
        tags=('materials', 'surface_finish'),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


ENEPIG_MIN_GOLD_THICKNESS_SPEC = ParameterSpec(
    parameter_id="enepig_min_gold_thickness",
    name="ENEPIG最小金厚(um)",
    description="ENEPIG minimum gold thickness in um",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('materials', 'surface_finish'),
    keywords=(
        'ENEPIG', '化镍钯金', '化学镀镍钯金', '最小金厚', '金厚',
        'ENEPIG gold thickness', 'ENEPIG-2U', 'ENEPIG-3U', 'ENEPIG-4U',
        '表面处理', 'Surface Finish', 'Finish', '金层', 'Au层',
        'IPC-4556', 'um', '微米', 'μin', '微英寸', 'Electroless Nickel Electroless Palladium Immersion Gold'
    ),
    predefined_query=[
                "What is the enepig minimum gold thickness?",
        "Find information about enepig minimum gold thickness",
        "ENEPIG最小金厚(um)是什么？",
    ],
    component_factory=build_enepig_min_gold_thickness_components,
)
