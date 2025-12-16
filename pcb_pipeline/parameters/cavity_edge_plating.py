from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "cavity_edge_plating.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "cavity_edge_plating_format.md"
)


def build_cavity_edge_plating_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="cavity_edge_plating",
        name="Cavity/板边电镀/深度控制锣/深度控制钻",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("cavity_edge_plating",),
        output_format="markdown",
        tags=('manufacturing',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


CAVITY_EDGE_PLATING_SPEC = ParameterSpec(
    parameter_id="cavity_edge_plating",
    name="Cavity/板边电镀/深度控制锣/深度控制钻",
    description="Cavity/Edge plating/Depth controlled routing/Depth control",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('manufacturing',),
    keywords=('腔体', 'Edge Plating', '电镀边', 'JSON', '边电镀', 'Cavity', 'Plated Edge'),
    predefined_query=[
                "What is the cavity/edge plating/depth control?",
        "Find information about cavity/edge plating/depth control",
        "Cavity/板边电镀/深度控制锣/深度控是什么？",
    ],
    component_factory=build_cavity_edge_plating_components,
)
