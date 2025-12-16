from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "pp_type.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "pp_type_format.md"
)


def build_pp_type_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="pp_type",
        name="PP类型",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("pp_type",),
        output_format="markdown",
        tags=('materials',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


PP_TYPE_SPEC = ParameterSpec(
    parameter_id="pp_type",
    name="PP类型",
    description="PP type (Prepreg type)",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('materials',),
    keywords=(
        'PP类型', 'Prepreg', 'PP', '半固化片', 'PREPREG',
        'PP-008', 'PP-009', 'PP-010', 'PP-2116', 'PP-3313',
        '叠层结构', 'Stack-up', '层压材料', 'Lamination Material',
        'Core/Prepreg', 'IPC-4101', 'IPC 4101/126', 'IPC 4101/26',
        '树脂含量', 'Resin Content', '玻璃布', 'Glass Cloth',
        '0.0032in', '0.08mm', '3.2mil', '0.1mm', '4mil',
        '层压', 'Lamination', '压合', 'Pressing'
    ),
    predefined_query=[
                "PP的层数及对应厚度是多少？请列出各PP的厚度及对应的厚度的张数",
    ],
    component_factory=build_pp_type_components,
)
