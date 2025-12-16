from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "enig_min_gold_thickness.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "enig_min_gold_thickness_format.md"
)


def build_enig_min_gold_thickness_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="enig_min_gold_thickness",
        name="ENIG最小金厚(um)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("enig_min_gold_thickness",),
        output_format="markdown",
        tags=('materials', 'surface_finish'),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


ENIG_MIN_GOLD_THICKNESS_SPEC = ParameterSpec(
    parameter_id="enig_min_gold_thickness",
    name="ENIG最小金厚(um)",
    description="ENIG minimum gold thickness in um",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('materials', 'surface_finish'),
    keywords=('ENIG最小金厚', 'ENEPIG', '金厚', 'um', '沉金', '微米', 'Minimum Gold', '最小金厚', 'ENIG', 'Gold Thickness'),
    predefined_query=[
                "ENIG最小金厚（um）",
    ],
    component_factory=build_enig_min_gold_thickness_components,
)
