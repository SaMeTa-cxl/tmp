from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "mech_drill_hole_count.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "mech_drill_hole_count_format.md"
)


def build_mech_drill_hole_count_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="mech_drill_hole_count",
        name="Mech drill孔数",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("mech_drill_hole_count",),
        output_format="markdown",
        tags=('holes',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


MECH_DRILL_HOLE_COUNT_SPEC = ParameterSpec(
    parameter_id="mech_drill_hole_count",
    name="Mech drill孔数",
    description="Mechanical drill hole count",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('holes',),
    keywords=('Count', 'Hole Count', 'JSON', '孔数', '钻孔数量', 'PCB', '机械钻孔', 'Drill Count', 'Mechanical Drill'),
    predefined_query=[
                "请说明此类PCB中的机械孔数量是多少？",
    ],
    component_factory=build_mech_drill_hole_count_components,
)
