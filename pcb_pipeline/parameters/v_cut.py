from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "v_cut.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "v_cut_format.md"
)


def build_v_cut_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="v_cut",
        name="V-cut",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("v_cut",),
        output_format="markdown",
        tags=('manufacturing',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


V_CUT_SPEC = ParameterSpec(
    parameter_id="v_cut",
    name="V-cut",
    description="V-cut specification",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('manufacturing',),
    keywords=(
        'V-cut', 'V-Groove', 'V-Score', 'V形切割', 'V形槽', 'V形刻痕',
        'Breakaway Tab', '拼板分离', 'Panel Separation', '分板工艺',
        'Depanelization', 'V-cut depth', 'V-Groove depth', 'V-Score depth',
        'V-cut angle', 'V形切割深度', 'V形切割角度', '剩余厚度',
        'Remaining Thickness', 'Panel Specifications', '拼板规格',
        'V-cut required', 'V-Groove required', 'V-Score required'
    ),
    predefined_query=[
                "是否存在V-Groove、V-Score或V-cut?"
    ],
    component_factory=build_v_cut_components,
)
