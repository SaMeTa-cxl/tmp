#!/usr/bin/env python3
"""
比较两个模型目录下的结果文件，找出参数答案的差异。

用法:
    python scripts/compare_results.py --dir1 results/qwen3-32B --dir2 results/deepseekv3.1
"""

import argparse
import json
import re
from pathlib import Path
from typing import Dict, List, Tuple, Any
from collections import defaultdict
import sys


def parse_summary_file(summary_path: Path) -> Dict[str, Dict[str, str]]:
    """
    解析summary文件，提取每个参数的答案和原文出处。
    
    Args:
        summary_path: summary文件路径
        
    Returns:
        字典，key为参数ID，value为包含答案和原文出处的字典
    """
    parameters = {}
    
    try:
        with open(summary_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"错误：无法读取文件 {summary_path}: {e}", file=sys.stderr)
        return parameters
    
    # 查找Parameters部分
    params_section_match = re.search(r'Parameters:\s*\n-+\n(.*)', content, re.DOTALL)
    if not params_section_match:
        print(f"警告：在 {summary_path} 中未找到Parameters部分", file=sys.stderr)
        return parameters
    
    params_section = params_section_match.group(1)
    
    # 匹配每个参数块
    # 格式: [parameter_id] 参数名称\n    答案: ...\n    原文出处: ...
    param_pattern = r'\[([^\]]+)\]\s+([^\n]+)\n\s+答案:\s*(.+?)(?=\n\s+原文出处:|\n\s+\[|\Z)'
    param_matches = re.finditer(param_pattern, params_section, re.DOTALL)
    
    for match in param_matches:
        param_id = match.group(1).strip()
        param_name = match.group(2).strip()
        answer = match.group(3).strip()
        
        # 提取原文出处（如果存在）
        source_match = re.search(
            r'原文出处:\s*(.+?)(?=\n\s+\[|\Z)',
            params_section[match.end():],
            re.DOTALL
        )
        source = source_match.group(1).strip() if source_match else ""
        
        parameters[param_id] = {
            "name": param_name,
            "answer": answer,
            "source": source,
        }
    
    return parameters


def extract_answer_from_json_value(value_str: str) -> str:
    """
    从JSON字符串中提取答案。
    
    Args:
        value_str: JSON格式的value字符串
        
    Returns:
        答案字符串
    """
    try:
        # 尝试解析JSON
        value_obj = json.loads(value_str)
        if isinstance(value_obj, dict):
            return value_obj.get("答案", value_str)
        return value_str
    except json.JSONDecodeError:
        # 如果不是有效的JSON，直接返回
        return value_str


def load_json_file(json_path: Path) -> Dict[str, Any]:
    """
    加载JSON文件。
    
    Args:
        json_path: JSON文件路径
        
    Returns:
        解析后的JSON对象
    """
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"错误：无法读取JSON文件 {json_path}: {e}", file=sys.stderr)
        return {}


def get_parameter_details_from_json(json_data: Dict[str, Any], param_id: str) -> Dict[str, Any]:
    """
    从JSON数据中提取指定参数的详细信息。
    
    Args:
        json_data: JSON数据对象
        param_id: 参数ID
        
    Returns:
        参数的详细信息字典
    """
    parameters = json_data.get("parameters", {})
    param_data = parameters.get(param_id, {})
    
    if not param_data:
        return {}
    
    # 提取关键信息
    details = {
        "value": param_data.get("value", ""),
        "retrieval": param_data.get("retrieval", {}),
        "compression": param_data.get("compression", {}),
        "format": param_data.get("format", {}),
        "metadata": param_data.get("metadata", {}),
    }
    
    # 解析value中的答案
    value_str = details.get("value", "")
    if value_str:
        try:
            value_obj = json.loads(value_str)
            if isinstance(value_obj, dict):
                details["parsed_answer"] = value_obj.get("答案", "")
                details["parsed_source"] = value_obj.get("原文出处", [])
        except json.JSONDecodeError:
            pass
    
    return details


def find_matching_files(dir1: Path, dir2: Path) -> List[Tuple[Path, Path, Path, Path]]:
    """
    找到两个目录中匹配的文件对。
    
    Args:
        dir1: 第一个目录
        dir2: 第二个目录
        
    Returns:
        匹配的文件对列表，每个元素为 (summary1, json1, summary2, json2)
    """
    # 获取所有summary文件
    summaries1 = sorted(dir1.glob("*_summary.txt"))
    summaries2 = sorted(dir2.glob("*_summary.txt"))
    
    print(f"  在 {dir1} 中找到 {len(summaries1)} 个summary文件")
    print(f"  在 {dir2} 中找到 {len(summaries2)} 个summary文件")
    
    # 提取任务名称（文件名开头的数字）
    def extract_task_name(path: Path) -> str:
        match = re.match(r'^(\d+)_', path.name)
        return match.group(1) if match else ""
    
    # 创建任务名到文件的映射
    task_to_files1 = {}
    for summary in summaries1:
        task_name = extract_task_name(summary)
        if task_name:
            # 查找对应的JSON文件（可能有多种格式）
            # 尝试格式: {task_name}_*_*.json
            json_pattern = f"{task_name}_*.json"
            json_files = list(summary.parent.glob(json_pattern))
            if json_files:
                json_file = json_files[0]  # 取第一个匹配的
                task_to_files1[task_name] = (summary, json_file)
            else:
                # 如果没找到，尝试直接替换
                json_file = summary.parent / summary.name.replace("_summary.txt", ".json")
                if json_file.exists():
                    task_to_files1[task_name] = (summary, json_file)
    
    task_to_files2 = {}
    for summary in summaries2:
        task_name = extract_task_name(summary)
        if task_name:
            json_pattern = f"{task_name}_*.json"
            json_files = list(summary.parent.glob(json_pattern))
            if json_files:
                json_file = json_files[0]
                task_to_files2[task_name] = (summary, json_file)
            else:
                json_file = summary.parent / summary.name.replace("_summary.txt", ".json")
                if json_file.exists():
                    task_to_files2[task_name] = (summary, json_file)
    
    print(f"  匹配到 {len(task_to_files1)} 个任务（dir1）")
    print(f"  匹配到 {len(task_to_files2)} 个任务（dir2）")
    
    # 找到匹配的任务
    matching_pairs = []
    common_tasks = set(task_to_files1.keys()) & set(task_to_files2.keys())
    print(f"  共同任务数: {len(common_tasks)}")
    
    for task_name in sorted(common_tasks):
        summary1, json1 = task_to_files1[task_name]
        summary2, json2 = task_to_files2[task_name]
        matching_pairs.append((summary1, json1, summary2, json2))
    
    return matching_pairs


def normalize_answer(answer: str) -> str:
    """
    标准化答案以便比较（去除多余空白、统一格式等）。
    
    Args:
        answer: 原始答案
        
    Returns:
        标准化后的答案
    """
    # 去除首尾空白
    normalized = answer.strip()
    # 将多个空白字符替换为单个空格
    normalized = re.sub(r'\s+', ' ', normalized)
    # 去除末尾的省略号
    normalized = re.sub(r'\.\.\.$', '', normalized)
    return normalized


def compare_results(
    dir1: Path,
    dir2: Path,
    output_file: Path,
) -> None:
    """
    比较两个目录下的结果文件。
    
    Args:
        dir1: 第一个目录（如 results/qwen3-32B）
        dir2: 第二个目录（如 results/deepseekv3.1）
        output_file: 输出文件路径
    """
    print(f"正在比较 {dir1} 和 {dir2}...")
    
    # 找到匹配的文件对
    matching_pairs = find_matching_files(dir1, dir2)
    
    if not matching_pairs:
        print(f"错误：未找到匹配的文件对", file=sys.stderr)
        return
    
    print(f"找到 {len(matching_pairs)} 对匹配的文件")
    
    # 统计信息
    total_same = 0
    total_different = 0
    all_differences = []
    
    # 处理每对文件
    for summary1, json1, summary2, json2 in matching_pairs:
        task_name = summary1.stem.split('_')[0]
        print(f"处理任务 {task_name}...")
        
        # 解析summary文件
        params1 = parse_summary_file(summary1)
        params2 = parse_summary_file(summary2)
        
        # 加载JSON文件
        json_data1 = load_json_file(json1)
        json_data2 = load_json_file(json2)
        
        # 找到所有参数的并集
        all_param_ids = set(params1.keys()) | set(params2.keys())
        
        # 比较每个参数
        for param_id in sorted(all_param_ids):
            param1 = params1.get(param_id, {})
            param2 = params2.get(param_id, {})
            
            answer1 = normalize_answer(param1.get("answer", ""))
            answer2 = normalize_answer(param2.get("answer", ""))
            
            # 比较答案
            if answer1 == answer2:
                total_same += 1
            else:
                total_different += 1
                
                # 收集差异信息
                difference = {
                    "task_name": task_name,
                    "parameter_id": param_id,
                    "parameter_name": param1.get("name", param2.get("name", "")),
                    "dir1_answer": param1.get("answer", ""),
                    "dir2_answer": param2.get("answer", ""),
                    "dir1_source": param1.get("source", ""),
                    "dir2_source": param2.get("source", ""),
                    "dir1_details": get_parameter_details_from_json(json_data1, param_id),
                    "dir2_details": get_parameter_details_from_json(json_data2, param_id),
                }
                all_differences.append(difference)
    
    # 生成报告
    report = {
        "summary": {
            "dir1": str(dir1),
            "dir2": str(dir2),
            "total_files_compared": len(matching_pairs),
            "total_parameters_compared": total_same + total_different,
            "same_count": total_same,
            "different_count": total_different,
            "same_percentage": round(total_same / (total_same + total_different) * 100, 2) if (total_same + total_different) > 0 else 0,
            "different_percentage": round(total_different / (total_same + total_different) * 100, 2) if (total_same + total_different) > 0 else 0,
        },
        "differences": all_differences,
    }
    
    # 保存报告
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print(f"\n比较完成！")
        print(f"统计信息:")
        print(f"  总文件对数: {len(matching_pairs)}")
        print(f"  总参数数: {total_same + total_different}")
        print(f"  相同答案: {total_same} ({report['summary']['same_percentage']}%)")
        print(f"  不同答案: {total_different} ({report['summary']['different_percentage']}%)")
        print(f"\n结果已保存到: {output_file}")
    except Exception as e:
        print(f"错误：无法保存结果文件: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="比较两个模型目录下的结果文件，找出参数答案的差异"
    )
    parser.add_argument(
        "--dir1",
        type=str,
        default="results/qwen3-32B",
        help="第一个目录路径（默认: results/qwen3-32B）",
    )
    parser.add_argument(
        "--dir2",
        type=str,
        default="results/deepseekv3.1",
        help="第二个目录路径（默认: results/deepseekv3.1）",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="results/comparison_report.json",
        help="输出文件路径（默认: results/comparison_report.json）",
    )
    
    args = parser.parse_args()
    
    dir1 = Path(args.dir1)
    dir2 = Path(args.dir2)
    output_file = Path(args.output)
    
    # 验证目录存在
    if not dir1.exists():
        print(f"错误：目录不存在: {dir1}", file=sys.stderr)
        sys.exit(1)
    
    if not dir2.exists():
        print(f"错误：目录不存在: {dir2}", file=sys.stderr)
        sys.exit(1)
    
    # 确保输出目录存在
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # 执行比较
    compare_results(dir1, dir2, output_file)


if __name__ == "__main__":
    main()

