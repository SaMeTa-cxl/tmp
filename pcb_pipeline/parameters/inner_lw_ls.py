from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "inner_lw_ls.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "inner_lw_ls_format.md"
)


def build_inner_lw_ls_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="inner_lw_ls",
        name="Inner LW/LS (um)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("inner_lw_ls",),
        output_format="markdown",
        tags=('routing',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


INNER_LW_LS_SPEC = ParameterSpec(
    parameter_id="inner_lw_ls",
    name="Inner LW/LS (um)",
    description="Inner line width and line space in um",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('routing',),
    keywords=('线宽', 'LW', 'LS', 'um', '线距', 'JSON', 'Line Width', 'Inner Layer', '内层', 'Line Space'),
    predefined_query=[
                "你知道 Inner LW/LS (um) 的参数值是多少吗？在电路板制造中，Inner LW/LS（内层线宽/线距，单位微米）是关键的工艺参数",
    ],
    component_factory=build_inner_lw_ls_components,
)
