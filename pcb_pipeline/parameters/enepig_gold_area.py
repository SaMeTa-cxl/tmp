from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "enepig_gold_area.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "enepig_gold_area_format.md"
)


def build_enepig_gold_area_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="enepig_gold_area",
        name="ENEPIG金面积(sqft/unit)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("enepig_gold_area",),
        output_format="markdown",
        tags=('materials', 'surface_finish'),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


ENEPIG_GOLD_AREA_SPEC = ParameterSpec(
    parameter_id="enepig_gold_area",
    name="ENEPIG金面积(sqft/unit)",
    description="ENEPIG gold area in sqft/unit",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('materials', 'surface_finish'),
    keywords=('ENEPIG金面积', 'ENEPIG', '金面积', 'JSON', '化学镀钯浸金', 'sqft', '平方英尺', 'Gold Area'),
    predefined_query=[
                "What is the enepig gold area?",
        "Find information about enepig gold area",
        "ENEPIG金面积(sqft/unit)是什么？",
    ],
    component_factory=build_enepig_gold_area_components,
)
