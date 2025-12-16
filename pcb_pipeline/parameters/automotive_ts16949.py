from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "automotive_ts16949.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "automotive_ts16949_format.md"
)


def build_automotive_ts16949_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="automotive_ts16949",
        name="是否汽车项目或要求TS16949",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("automotive_ts16949",),
        output_format="markdown",
        tags=('certification',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


AUTOMOTIVE_TS16949_SPEC = ParameterSpec(
    parameter_id="automotive_ts16949",
    name="是否汽车项目或要求TS16949",
    description="Is it an automotive project or requires TS16949",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('certification',),
    keywords=('Quality Standard', '质量标准', 'JSON', '汽车', 'Automotive', 'TS16949'),
    predefined_query=[
                "What is the automotive/ts16949?",
        "Find information about automotive/ts16949",
        "是否汽车项目或要求TS16949是什么？",
    ],
    component_factory=build_automotive_ts16949_components,
)
