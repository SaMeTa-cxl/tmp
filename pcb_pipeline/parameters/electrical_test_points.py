from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "electrical_test_points.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "electrical_test_points_format.md"
)


def build_electrical_test_points_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="electrical_test_points",
        name="电测点数(点/unit)",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("electrical_test_points",),
        output_format="markdown",
        tags=('testing',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


ELECTRICAL_TEST_POINTS_SPEC = ParameterSpec(
    parameter_id="electrical_test_points",
    name="电测点数(点/unit)",
    description="Electrical test points (points/unit)",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('testing',),
    keywords=('电测', 'ET', '测试点', 'Electrical Test', '电测点数', 'JSON', 'Flying Probe', '电测点', 'Test Points'),
    predefined_query=[
                "What is the electrical test points?",
        "Find information about electrical test points",
        "电测点数(点/unit)是什么？",
    ],
    component_factory=build_electrical_test_points_components,
)
