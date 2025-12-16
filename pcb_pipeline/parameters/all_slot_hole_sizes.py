from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "all_slot_hole_sizes.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "all_slot_hole_sizes_format.md"
)


def build_all_slot_hole_sizes_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="all_slot_hole_sizes",
        name="所有槽孔尺寸(um)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("all_slot_hole_sizes",),
        output_format="markdown",
        tags=('holes',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


ALL_SLOT_HOLE_SIZES_SPEC = ParameterSpec(
    parameter_id="all_slot_hole_sizes",
    name="所有槽孔尺寸(um)",
    description="All slot hole sizes in um",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('holes',),
    keywords=('孔径', 'Hole Diameter', '槽', 'um', '所有槽孔尺寸', 'JSON', '孔尺寸', 'Slot Hole', '槽孔', 'Hole Size'),
    predefined_query=[
                "请给出PCB中所有槽孔的尺寸",
    ],
    component_factory=build_all_slot_hole_sizes_components,
)
