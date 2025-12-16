from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "enepig_min_pd_thickness.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "enepig_min_pd_thickness_format.md"
)


def build_enepig_min_pd_thickness_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="enepig_min_pd_thickness",
        name="ENEPIG最小Pd厚(um)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("enepig_min_pd_thickness",),
        output_format="markdown",
        tags=('materials', 'surface_finish'),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


ENEPIG_MIN_PD_THICKNESS_SPEC = ParameterSpec(
    parameter_id="enepig_min_pd_thickness",
    name="ENEPIG最小Pd厚(um)",
    description="ENEPIG minimum Palladium thickness in um",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('materials', 'surface_finish'),
    keywords=('钯', 'ENEPIG', 'um', 'JSON', '化学镀钯浸金', 'Pd厚', 'Palladium', 'Pd Thickness'),
    predefined_query=[
                "What is the enepig minimum palladium thickness?",
        "Find information about enepig minimum palladium thickness",
        "ENEPIG最小Pd厚(um)是什么？",
    ],
    component_factory=build_enepig_min_pd_thickness_components,
)
