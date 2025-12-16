from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "max_pth_through_hole_aperture.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "max_pth_through_hole_aperture_format.md"
)


def build_max_pth_through_hole_aperture_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="max_pth_through_hole_aperture",
        name="最大PTH通孔孔径(um)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("max_pth_through_hole_aperture",),
        output_format="markdown",
        tags=('holes',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


MAX_PTH_THROUGH_HOLE_APERTURE_SPEC = ParameterSpec(
    parameter_id="max_pth_through_hole_aperture",
    name="最大PTH通孔孔径(um)",
    description="Maximum PTH through-hole aperture in um",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('holes',),
    keywords=('通孔', '孔径', 'Maximum', 'Through Hole', 'mm', '最大PTH通孔孔径', '孔孔', 'JSON', '最大', 'PTH'),
    predefined_query=[
        "最大PTH通孔孔径(um)是什么？",
    ],
    component_factory=build_max_pth_through_hole_aperture_components,
)
