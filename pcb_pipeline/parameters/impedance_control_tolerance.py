from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "impedance_control_tolerance.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "impedance_control_tolerance_format.md"
)


def build_impedance_control_tolerance_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="impedance_control_tolerance",
        name="Impedance控制公差",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("impedance_control_tolerance",),
        output_format="markdown",
        tags=('electrical',),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


IMPEDANCE_CONTROL_TOLERANCE_SPEC = ParameterSpec(
    parameter_id="impedance_control_tolerance",
    name="Impedance控制公差",
    description="Impedance control tolerance",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags=('electrical',),
    keywords=(
        '阻抗控制公差', 'Impedance Control Tolerance', 'Controlled Impedance',
        'Impedance Tolerance', '特性阻抗公差', 'Z0 tolerance', '阻抗公差',
        'Characteristic Impedance', 'Z0', '50 ohm', '50Ω', '90 ohm', '90Ω',
        '100 ohm', '100Ω', '单端阻抗', 'Single-ended Impedance', '差分阻抗',
        'Differential Impedance', '±10%', '±8%', '±5%', '百分比公差',
        'Percentage Tolerance', '绝对值公差', 'Absolute Tolerance',
        'Impedance Table', '阻抗表格', '传输线结构', 'Transmission Line Structure',
        'Microstrip', '微带线', 'Stripline', '带状线', 'Edge-Coupled', '边缘耦合',
        '线宽', 'Trace Width', '线距', 'Trace Spacing', '介质厚度', 'Dielectric Thickness',
        '介电常数', 'Dielectric Constant', 'Dk', 'FAB Notes', '制板要求'
    ),
    predefined_query=[
                "该PCB设计的阻抗控制公差要求是什么？请说明特性阻抗的允许偏差值，包括单端阻抗和差分阻抗的公差范围。What are the specific requirements for Impedance control tolerance in this PCB specification? How are impedance tolerance, characteristic impedance deviation, and impedance control specifications defined?",
    ],
    component_factory=build_impedance_control_tolerance_components,
)
