#!/usr/bin/env python3
"""
测试图片中38个参数的便捷脚本

使用方法:
    python scripts/test_image_params.py --file-list "test/1.md" --task-name "test"
"""

import argparse
import subprocess
import sys
from pathlib import Path

# 图片中的38个参数（按顺序）
IMAGE_PARAMETERS = [
    "PAD to PAD space (um)",
    "V-cut",
    "NPTH孔到铜间距(um)",
    "ENIG金面积(sqft/unit)",
    "unit/set",
    "unit size (mm)",
    "制作标准",
    "set size (mm)",
    "Outer LW/LS (um)",
    "Customer P/N",
    "字符类型",
    "Via Pad size (um)",
    "Material要求",
    "ENIG最小金厚(um)",
    "min. Mech drill size (mm)最小机械孔",
    "Mech drill孔数",
    "Layer",
    "Structure",
    "板翘曲",
    "Inner copper thickness (um)",
    "PP类型",
    "铜箔类型",
    "绿油类型或颜色要求",
    "电测条件及参数",
    "Inner LW/LS (um)",
    "绿油厚度(um)",
    "所有槽孔尺寸(um)",
    "PAD to Line space (um)",
    "最大PTH通孔孔径(um)",
    "PTH孔铜厚(um)",
    "板厚及公差(mm)",
    "Impedance控制公差",
    "外形公差",
    "表面处理类型",
    "Outer copper thickness (um)",
    "CCL(硬板材料)类型",
    "Line to Line space (um)",
    "min. Mech pad size (mm)最小机械孔对应的最小焊盘要求",
]


def main():
    parser = argparse.ArgumentParser(
        description="测试图片中的38个参数",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 基本用法
  python scripts/test_image_params.py --file-list "test/1.md" --task-name "test"
  
  # 等待完成
  python scripts/test_image_params.py --file-list "test/1.md" --task-name "test" --wait
  
  # 只测试部分参数（前10个）
  python scripts/test_image_params.py --file-list "test/1.md" --task-name "test" --limit 10
        """
    )
    
    parser.add_argument(
        "--file-list",
        nargs="+",
        required=True,
        help="文件列表（MinIO 路径）"
    )
    parser.add_argument(
        "--task-name",
        default="image_params_test",
        help="任务名称 (默认: image_params_test)"
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="服务器主机地址 (默认: 127.0.0.1)"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="服务器端口 (默认: 8000)"
    )
    parser.add_argument(
        "--wait",
        action="store_true",
        help="等待任务完成"
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="限制测试的参数数量（用于测试）"
    )
    
    args = parser.parse_args()
    
    # 确定要测试的参数
    parameters = IMAGE_PARAMETERS
    if args.limit:
        parameters = parameters[:args.limit]
        print(f"ℹ 限制测试前 {args.limit} 个参数")
    
    print(f"ℹ 准备测试 {len(parameters)} 个参数")
    print(f"ℹ 任务名称: {args.task_name}")
    print(f"ℹ 文件列表: {args.file_list}")
    
    # 构建命令
    test_script = Path(__file__).parent.parent / "tests" / "test_api_manual.py"
    cmd = [
        sys.executable,
        str(test_script),
        "--file-list"] + args.file_list + [
        "--task-name", args.task_name,
        "--host", args.host,
        "--port", str(args.port),
        "--parameter-list"] + parameters
    
    if args.wait:
        cmd.append("--wait")
    
    print(f"\n执行命令:")
    print(" ".join(cmd))
    print()
    
    # 执行命令
    try:
        result = subprocess.run(cmd, check=False)
        sys.exit(result.returncode)
    except KeyboardInterrupt:
        print("\n用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"执行错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

