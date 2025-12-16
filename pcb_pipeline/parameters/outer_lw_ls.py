from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "outer_lw_ls.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "outer_lw_ls_format.md"
)


def build_outer_lw_ls_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="outer_lw_ls",
        name="Outer LW/LS (um)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("outer_lw_ls",),
        output_format="markdown",
        tags=('routing',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


OUTER_LW_LS_SPEC = ParameterSpec(
    parameter_id="outer_lw_ls",
    name="Outer LW/LS (um)",
    description="Outer line width and line space in um",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('routing',),
    keywords=('线宽', 'LW', 'LS', 'um', '线距', 'JSON', '外层', 'Outer Layer', 'Line Width', 'Line Space'),
    predefined_query=[
                "Outer LW/LS的值是多少?",
    ],
    component_factory=build_outer_lw_ls_components,
)
