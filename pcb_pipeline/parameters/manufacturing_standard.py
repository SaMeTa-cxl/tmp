from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "manufacturing_standard.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "manufacturing_standard_format.md"
)


def build_manufacturing_standard_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="manufacturing_standard",
        name="制作标准",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("manufacturing_standard",),
        output_format="markdown",
        tags=('quality',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


MANUFACTURING_STANDARD_SPEC = ParameterSpec(
    parameter_id="manufacturing_standard",
    name="制作标准",
    description="Manufacturing standard specification",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('quality','Acceptability of PCB'),
    keywords=(
        '制作标准', 'Manufacturing Standard', '制作与封装要求', '制造标准',
        'IPC', 'IPC-6012', 'IPC-4101', 'IPC-4552', 'IPC-4556', 'IPC-SM-840C',
        'IPC-SM-850', 'IPC-4761', 'IPC-4781', 'IPC-9252', 'IPC Class',
        'Class 1', 'Class 2', 'Class 3', 'Class T', 'Class H', '标准', 'Standard',
        'Acceptability', 'Acceptability of PCB', '质量等级', 'Quality Class'
    ),
    predefined_query=[
        "PCB制作与封装要求参照标准",
    ],
    component_factory=build_manufacturing_standard_components,
)
