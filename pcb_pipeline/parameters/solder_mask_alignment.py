from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "solder_mask_alignment.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "solder_mask_alignment_format.md"
)


def build_solder_mask_alignment_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="solder_mask_alignment",
        name="绿油对准度要求",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("solder_mask_alignment",),
        output_format="markdown",
        tags=('quality',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


SOLDER_MASK_ALIGNMENT_SPEC = ParameterSpec(
    parameter_id="solder_mask_alignment",
    name="绿油对准度要求",
    description="Solder mask alignment requirements",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('quality',),
    keywords=('um', 'Alignment', 'Registration', 'JSON', '套准', '绿油对准度要求', '对位', 'Solder Mask', '阻焊'),
    predefined_query=[
                "What is the solder mask alignment?",
        "Find information about solder mask alignment",
        "绿油对准度要求是什么？",
    ],
    component_factory=build_solder_mask_alignment_components,
)
