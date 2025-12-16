from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "laser_via_quantity.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "laser_via_quantity_format.md"
)


def build_laser_via_quantity_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="laser_via_quantity",
        name="Laser via 数量",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("laser_via_quantity",),
        output_format="markdown",
        tags=('holes', 'vias'),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


LASER_VIA_QUANTITY_SPEC = ParameterSpec(
    parameter_id="laser_via_quantity",
    name="Laser via 数量",
    description="Laser via quantity",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('holes', 'vias'),
    keywords=('Laser Via', '激光孔', '盲孔', 'JSON', 'Quantity', 'Via Count', '数量', '孔数量', 'Blind Via'),
    predefined_query=[
                "What is the laser via quantity?",
        "Find information about laser via quantity",
        "Laser via 数量是什么？",
    ],
    component_factory=build_laser_via_quantity_components,
)
