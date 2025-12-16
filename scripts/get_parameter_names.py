#!/usr/bin/env python3
"""获取所有已注册的参数名称列表"""

import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from pcb_pipeline.parameters import PARAMETER_MAP

# 获取所有参数名称并排序
parameter_names = sorted([spec.name for spec in PARAMETER_MAP.values()])

print("=" * 60)
print("已注册的参数名称列表（共 {} 个）".format(len(parameter_names)))
print("=" * 60)
print()

for i, name in enumerate(parameter_names, 1):
    spec = PARAMETER_MAP[[s.parameter_id for s in PARAMETER_MAP.values() if s.name == name][0]]
    print(f"{i:2d}. {name}")
    print(f"     ID: {spec.parameter_id}")
    print(f"     描述: {spec.description}")
    print()

print("=" * 60)
print("参数名称列表（用于 API 请求）:")
print("=" * 60)
print(", ".join(f'"{name}"' for name in parameter_names))

