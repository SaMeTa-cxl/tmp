from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "pth_hole_copper_thickness.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "pth_hole_copper_thickness_format.md"
)


def build_pth_hole_copper_thickness_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="pth_hole_copper_thickness",
        name="PTH孔铜厚(um)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("pth_hole_copper_thickness",),
        output_format="markdown",
        tags=('holes',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


PTH_HOLE_COPPER_THICKNESS_SPEC = ParameterSpec(
    parameter_id="pth_hole_copper_thickness",
    name="PTH孔铜厚(um)",
    description="PTH hole copper thickness in um",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('holes',),
    keywords=(
        'PTH孔铜厚', 'PTH Hole Copper Thickness', 'Hole Wall Copper Thickness',
        'Minimum Copper Thickness', 'Plating Thickness', '孔内壁电镀铜层',
        '孔壁铜厚', '电镀铜厚', 'Plated Through Hole', '电镀通孔',
        'IPC Class 1', 'IPC Class 2', 'IPC Class 3', 'Follow IPC Class',
        '25um', '20um', '30um', '0.001 inch', '1 mil', '25.4um',
        '最小孔铜厚', 'Minimum Plating', 'Hole Copper', '孔铜',
        'Through Hole', '通孔', 'Plated Hole', '电镀孔'
    ),
    predefined_query=[
                "此PCB的PTH孔铜厚（um）是多少？",
    ],
    component_factory=build_pth_hole_copper_thickness_components,
)
