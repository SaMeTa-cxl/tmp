from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "asymmetric_structure.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "asymmetric_structure_format.md"
)


def build_asymmetric_structure_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="asymmetric_structure",
        name="不对称结构",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("asymmetric_structure",),
        output_format="markdown",
        tags=('structure',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


ASYMMETRIC_STRUCTURE_SPEC = ParameterSpec(
    parameter_id="asymmetric_structure",
    name="不对称结构",
    description="Asymmetric structure specification",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('structure',),
    keywords=('Asymmetric', '不对称结构', '不对称', 'Asymmetry', 'Structure', 'JSON', '非对称', '结构'),
    predefined_query=[
                "What is the asymmetric structure?",
        "Find information about asymmetric structure",
        "不对称结构是什么？",
    ],
    component_factory=build_asymmetric_structure_components,
)
