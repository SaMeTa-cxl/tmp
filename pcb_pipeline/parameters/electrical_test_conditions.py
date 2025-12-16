from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "electrical_test_conditions.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "electrical_test_conditions_format.md"
)


def build_electrical_test_conditions_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="electrical_test_conditions",
        name="电测条件及参数",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("electrical_test_conditions",),
        output_format="markdown",
        tags=('testing',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


ELECTRICAL_TEST_CONDITIONS_SPEC = ParameterSpec(
    parameter_id="electrical_test_conditions",
    name="电测条件及参数",
    description="Electrical test conditions and parameters",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('testing',),
    keywords=(
        '电测条件', 'Electrical Test Conditions', '电测', 'Electrical Test',
        'E-test', '连通性测试', 'Continuity Test', '绝缘测试', 'Isolation Test',
        '网表测试', 'Netlist Testing', 'Full Netlist Testing', 'IPC-9252',
        '飞针测试', 'Flying Probe Test', '夹具测试', 'Fixture Test',
        'Bed of Nails', '兆欧表测试', 'Megger Test', '电测报告',
        'Electrical Test Report', '100% Electrically Tested', '电测试',
        '电气测试', 'Electrical Verification', 'IPC-D-356A'
    ),
    predefined_query=[
                "提供的 PCB 文件里，电测的具体实施条件与详细参数数值如何表述？",
    ],
    component_factory=build_electrical_test_conditions_components,
)
