from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "laser_via_size.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "laser_via_size_format.md"
)


def build_laser_via_size_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="laser_via_size",
        name="Laser via size (um)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("laser_via_size",),
        output_format="markdown",
        tags=('holes', 'vias'),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


LASER_VIA_SIZE_SPEC = ParameterSpec(
    parameter_id="laser_via_size",
    name="Laser via size (um)",
    description="Laser via size in um",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('holes', 'vias'),
    keywords=('Laser Via', '激光孔', '盲孔', 'Microvia', 'um', 'JSON', '孔尺寸', 'Via Size', 'Blind Via'),
    predefined_query=[
                "What is the laser via size?",
        "Find information about laser via size",
        "Laser via size (um)是什么？",
    ],
    component_factory=build_laser_via_size_components,
)
