from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "mixed_material_pressing.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "mixed_material_pressing_format.md"
)


def build_mixed_material_pressing_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="mixed_material_pressing",
        name="板料混压",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("mixed_material_pressing",),
        output_format="markdown",
        tags=('materials',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


MIXED_MATERIAL_PRESSING_SPEC = ParameterSpec(
    parameter_id="mixed_material_pressing",
    name="板料混压",
    description="Mixed material pressing specification",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('materials',),
    keywords=('Mixed Material', '层压', '混合材料', 'Pressing', '板料', 'Lamination', 'JSON', '压合', '板料混压'),
    predefined_query=[
                "What is the mixed material pressing?",
        "Find information about mixed material pressing",
        "板料混压是什么？",
    ],
    component_factory=build_mixed_material_pressing_components,
)
