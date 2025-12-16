from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "enig_gold_area.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "enig_gold_area_format.md"
)


def build_enig_gold_area_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="enig_gold_area",
        name="ENIG金面积(sqft/unit)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("enig_gold_area",),
        output_format="markdown",
        tags=('materials', 'surface_finish'),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


ENIG_GOLD_AREA_SPEC = ParameterSpec(
    parameter_id="enig_gold_area",
    name="ENIG金面积(sqft/unit)",
    description="ENIG gold area in sqft/unit",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('materials', 'surface_finish'),
    keywords=('Gold Finger', '金面积', '沉金', '层铜厚', 'JSON', 'sqft', '平方英尺', 'ENIG', '金手指', 'Gold Area'),
    predefined_query=[
                "每单元PCB镀金面积是多少",
    ],
    component_factory=build_enig_gold_area_components,
)
