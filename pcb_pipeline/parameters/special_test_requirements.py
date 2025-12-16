from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "special_test_requirements.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "special_test_requirements_format.md"
)


def build_special_test_requirements_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="special_test_requirements",
        name="特殊测试要求",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("special_test_requirements",),
        output_format="markdown",
        tags=('testing',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


SPECIAL_TEST_REQUIREMENTS_SPEC = ParameterSpec(
    parameter_id="special_test_requirements",
    name="特殊测试要求",
    description="Special test requirements",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('testing',),
    keywords=('特殊测试要求', '特殊测试', 'Special Test', 'JSON', 'Test Requirements', 'Testing', '测试要求'),
    predefined_query=[
                "What is the special test requirements?",
        "Find information about special test requirements",
        "特殊测试要求是什么？",
    ],
    component_factory=build_special_test_requirements_components,
)
