#!/usr/bin/env python3
"""
根据提示词文件为每个参数提取并更新 keywords 字段。

该脚本会：
1. 读取所有参数文件和对应的提示词文件
2. 根据参数名称和提示词内容提取 PCB 行业术语（中英文）
3. 更新每个参数文件的 keywords 字段
"""

import re
from pathlib import Path
from typing import Dict, List, Set

# PCB 行业术语映射表（根据参数类型）
# 每个参数对应 5-10 个关键词（中英文混合）
PARAMETER_KEYWORDS_MAP = {
    # 层数相关
    "layers": ["Layer", "层数", "Layer Count", "叠层", "Stack-up", "Multilayer", "多层板", "硬板", "软板"],
    
    # 板厚相关
    "board_thickness_tolerance": ["Board Thickness", "板厚", "Thickness", "厚度", "Tolerance", "公差", "Finished Thickness", "成品板厚", "mm"],
    "board_warpage": ["Board Warpage", "板翘曲", "Warpage", "翘曲", "Bow", "弯曲", "Twist", "扭曲", "Flatness", "平整度"],
    
    # 槽孔相关
    "all_slot_hole_sizes": ["Slot Hole", "槽孔", "Slot", "槽", "Hole Size", "孔尺寸", "Hole Diameter", "孔径", "um"],
    
    # 表面处理相关
    "surface_finish_type": ["Surface Finish", "表面处理", "HASL", "喷锡", "ENIG", "沉金", "OSP", "ENEPIG", "化学镀钯浸金"],
    "enig_min_gold_thickness": ["ENIG", "沉金", "Gold Thickness", "金厚", "Minimum Gold", "最小金厚", "um", "微米"],
    "enig_gold_area": ["ENIG", "沉金", "Gold Area", "金面积", "sqft", "平方英尺", "Gold Finger", "金手指"],
    "enepig_min_gold_thickness": ["ENEPIG", "化学镀钯浸金", "Gold Thickness", "金厚", "Minimum Gold", "最小金厚", "um"],
    "enepig_min_pd_thickness": ["ENEPIG", "化学镀钯浸金", "Palladium", "钯", "Pd Thickness", "Pd厚", "um"],
    "enepig_gold_area": ["ENEPIG", "化学镀钯浸金", "Gold Area", "金面积", "sqft", "平方英尺"],
    
    # 材料相关
    "material_requirements": ["Material", "材料", "FR4", "基材", "Substrate", "Halogen-Free", "无卤", "Lead-Free", "无铅"],
    "ccl_type": ["CCL", "覆铜板", "Copper Clad Laminate", "基材", "Substrate", "FR4", "Rogers", "Taconic"],
    "copper_foil_type": ["Copper Foil", "铜箔", "Foil Type", "箔类型", "oz", "盎司", "Copper", "铜"],
    "pp_type": ["PP", "半固化片", "Prepreg", "Resin", "树脂", "Glass", "玻璃", "Fiber", "纤维"],
    
    # 线宽线距相关
    "inner_lw_ls": ["Inner Layer", "内层", "Line Width", "线宽", "Line Space", "线距", "LW", "LS", "um"],
    "outer_lw_ls": ["Outer Layer", "外层", "Line Width", "线宽", "Line Space", "线距", "LW", "LS", "um"],
    "line_to_line_space": ["Line to Line", "线到线", "Line Space", "线距", "Trace Spacing", "走线间距", "um"],
    "pad_to_line_space": ["PAD to Line", "焊盘到线", "Pad Space", "焊盘间距", "um", "微米"],
    "pad_to_pad_space": ["PAD to PAD", "焊盘到焊盘", "Pad Space", "焊盘间距", "um", "微米"],
    
    # 铜厚相关
    "outer_copper_thickness": ["Outer Copper", "外层铜厚", "Copper Thickness", "铜厚", "Finished Copper", "成品铜厚", "oz", "um"],
    "inner_copper_thickness": ["Inner Copper", "内层铜厚", "Copper Thickness", "铜厚", "Internal Copper", "内层铜", "oz", "um"],
    "pth_hole_copper_thickness": ["PTH", "通孔", "Hole Copper", "孔铜", "Copper Thickness", "铜厚", "um"],
    
    # 孔相关
    "min_mech_drill_size": ["Mechanical Drill", "机械钻孔", "Drill Size", "钻孔尺寸", "Hole Size", "孔尺寸", "mm", "mil"],
    "min_mech_pad_size": ["Mechanical Pad", "机械焊盘", "Pad Size", "焊盘尺寸", "Minimum Pad", "最小焊盘", "mm"],
    "mech_drill_hole_count": ["Mechanical Drill", "机械钻孔", "Hole Count", "孔数", "Drill Count", "钻孔数量", "Count"],
    "laser_via_size": ["Laser Via", "激光孔", "Blind Via", "盲孔", "Via Size", "孔尺寸", "um", "Microvia"],
    "laser_via_quantity": ["Laser Via", "激光孔", "Via Count", "孔数量", "Blind Via", "盲孔", "Quantity", "数量"],
    "via_pad_size": ["Via Pad", "过孔焊盘", "Pad Size", "焊盘尺寸", "Via", "过孔", "um"],
    "pth_hole_to_copper_spacing": ["PTH", "通孔", "Hole to Copper", "孔到铜", "Spacing", "间距", "um"],
    "npth_hole_to_copper_spacing": ["NPTH", "非金属化孔", "Hole to Copper", "孔到铜", "Spacing", "间距", "um"],
    "max_pth_through_hole_aperture": ["PTH", "通孔", "Through Hole", "通孔", "Aperture", "孔径", "Maximum", "最大", "mm"],
    
    # 阻焊相关
    "solder_mask_type_color": ["Solder Mask", "阻焊", "Solder Resist", "防焊", "Color", "颜色", "Green", "绿色", "LPI"],
    "solder_mask_thickness": ["Solder Mask", "阻焊", "Mask Thickness", "阻焊厚度", "um", "mil", "Solder Resist"],
    "solder_mask_alignment": ["Solder Mask", "阻焊", "Alignment", "对位", "Registration", "套准", "um"],
    
    # 阻抗相关
    "impedance_control_tolerance": ["Impedance", "阻抗", "Impedance Control", "阻抗控制", "Tolerance", "公差", "Z0", "Ohm", "欧姆"],
    
    # 结构相关
    "structure": ["Structure", "结构", "PCB Structure", "PCB结构", "Rigid", "硬板", "Flex", "软板", "Rigid-Flex"],
    "asymmetric_structure": ["Asymmetric", "不对称", "Structure", "结构", "Asymmetry", "非对称"],
    "mixed_material_pressing": ["Mixed Material", "混合材料", "Pressing", "压合", "Lamination", "层压"],
    "copper_filling": ["Copper Filling", "铜填充", "Via Filling", "孔填充", "Filled Via", "填孔"],
    "vippo": ["VIPPO", "Via in Pad Plated Over", "盘中孔", "Via in Pad", "盘中过孔"],
    "backdrill": ["Backdrill", "背钻", "Controlled Depth Drill", "控深钻", "Counterbore", "沉头孔"],
    "bevel": ["Bevel", "斜边", "Chamfer", "倒角", "Edge Bevel", "板边斜角"],
    "cavity_edge_plating": ["Cavity", "腔体", "Edge Plating", "边电镀", "Plated Edge", "电镀边"],
    "llv_design": ["LLV", "Low Loss Via", "低损耗过孔", "Via Design", "过孔设计"],
    "automotive_ts16949": ["TS16949", "Automotive", "汽车", "Quality Standard", "质量标准"],
    "special_test_requirements": ["Special Test", "特殊测试", "Test Requirements", "测试要求", "Testing"],
    
    # 尺寸相关
    "unit_size": ["Unit Size", "单元尺寸", "Size", "尺寸", "mm", "毫米", "Unit", "单元"],
    "set_size": ["Set Size", "拼版尺寸", "Panel Size", "拼板尺寸", "mm", "毫米", "Set", "拼"],
    "unit_per_set": ["Unit per Set", "每拼单元数", "Units", "单元数", "Set", "拼", "Panel", "拼板"],
    "routing_length": ["Routing Length", "走线长度", "Trace Length", "线路长度", "mm", "毫米"],
    
    # 公差相关
    "outline_tolerance": ["Outline", "外形", "Tolerance", "公差", "Dimension", "尺寸", "±", "mm"],
    "layer_to_layer_alignment": ["Layer Alignment", "层间对位", "Alignment", "对位", "Registration", "套准", "um"],
    
    # 订单相关
    "order_quantity": ["Order Quantity", "订单数量", "Quantity", "数量", "Qty", "PCS", "件"],
    "order_type": ["Order Type", "订单类型", "Type", "类型", "Sample", "样品", "Production", "生产"],
    "order_price_type": ["Price Type", "价格类型", "RMB", "人民币", "USD", "美元", "Currency", "货币"],
    "delivery_method": ["Delivery Method", "交货方式", "Delivery", "交货", "Shipping", "运输"],
    "customer_pn": ["Customer P/N", "客户料号", "Part Number", "料号", "P/N", "Part No"],
    
    # 测试相关
    "electrical_test_points": ["Electrical Test", "电测", "Test Points", "测试点", "ET", "电测点", "Flying Probe"],
    "electrical_test_conditions": ["Electrical Test", "电测", "Test Conditions", "测试条件", "Testing", "测试"],
    "xout_quantity_requirement": ["X-out", "报废", "Scrap", "废品", "Quantity", "数量", "Requirement", "要求"],
    
    # 其他
    "character_type": ["Character", "字符", "Silkscreen", "丝印", "Legend", "图例", "Printing", "印刷"],
    "manufacturing_standard": ["Manufacturing Standard", "制作标准", "Standard", "标准", "IPC", "Class", "等级"],
    "msap_layer_count": ["MSAP", "Modified Semi-Additive Process", "改良半加成法", "Layer Count", "层数"],
    "ccl_type": ["CCL", "覆铜板", "Copper Clad Laminate", "基材", "Substrate", "FR4"]
}


def extract_keywords_from_prompt(prompt_path: Path, parameter_name: str, parameter_id: str) -> List[str]:
    """
    从提示词文件和参数信息中提取关键词。
    
    Args:
        prompt_path: 提示词文件路径
        parameter_name: 参数名称（中文）
        parameter_id: 参数ID
        
    Returns:
        关键词列表（5-10个）
    """
    keywords: Set[str] = set()
    
    # 1. 优先从映射表中获取基础关键词
    if parameter_id in PARAMETER_KEYWORDS_MAP:
        keywords.update(PARAMETER_KEYWORDS_MAP[parameter_id])
    else:
        # 尝试从参数ID推断类别
        param_id_lower = parameter_id.lower()
        if "layer" in param_id_lower:
            keywords.update(PARAMETER_KEYWORDS_MAP.get("layers", []))
        elif "copper" in param_id_lower:
            keywords.update(PARAMETER_KEYWORDS_MAP.get("outer_copper_thickness", []))
        elif "hole" in param_id_lower or "drill" in param_id_lower or "via" in param_id_lower:
            keywords.update(PARAMETER_KEYWORDS_MAP.get("min_mech_drill_size", []))
        elif "solder" in param_id_lower or "mask" in param_id_lower:
            keywords.update(PARAMETER_KEYWORDS_MAP.get("solder_mask_type_color", []))
        elif "material" in param_id_lower:
            keywords.update(PARAMETER_KEYWORDS_MAP.get("material_requirements", []))
        elif "order" in param_id_lower:
            keywords.update(PARAMETER_KEYWORDS_MAP.get("order_quantity", []))
        elif "test" in param_id_lower:
            keywords.update(PARAMETER_KEYWORDS_MAP.get("electrical_test_points", []))
        elif "impedance" in param_id_lower:
            keywords.update(PARAMETER_KEYWORDS_MAP.get("impedance_control_tolerance", []))
    
    # 2. 从参数名称中提取关键词
    if parameter_name:
        # 提取中文部分（去除括号内容）
        chinese_part = re.sub(r'[\(（].*?[\)）]', '', parameter_name).strip()
        if chinese_part and len(chinese_part) <= 10:  # 避免过长的名称
            keywords.add(chinese_part)
        
        # 提取英文缩写（2-6个大写字母）
        english_matches = re.findall(r'\b[A-Z]{2,6}\b', parameter_name)
        keywords.update(english_matches)
    
    # 3. 如果提示词文件存在，尝试从中提取
    if prompt_path.exists():
        try:
            content = prompt_path.read_text(encoding='utf-8')
            
            # 提取常见的PCB术语（英文缩写，如 HASL, ENIG, OSP 等）
            pcb_terms_en = re.findall(r'\b([A-Z]{2,}(?:-[A-Z]+)?)\b', content)
            # 过滤掉常见的非PCB术语
            common_words = {'THE', 'AND', 'OR', 'FOR', 'ARE', 'NOT', 'ALL', 'CAN', 'USE', 'WITH', 'FROM', 'THIS', 'THAT'}
            pcb_terms_filtered = [t for t in pcb_terms_en if t not in common_words and 2 <= len(t) <= 10]
            keywords.update(pcb_terms_filtered[:5])  # 最多取5个
            
            # 提取常见的中文术语（2-4字）
            chinese_phrases = re.findall(r'[板孔层厚距宽距铜金焊阻阻抗测材料型号]{2,4}', content)
            keywords.update(chinese_phrases[:5])  # 最多取5个
            
        except Exception as e:
            print(f"警告: 无法读取提示词文件 {prompt_path}: {e}")
    
    # 4. 去重、过滤并限制数量（5-10个）
    keywords_list = []
    seen = set()
    
    for kw in keywords:
        # 过滤空字符串和过长的关键词
        if kw and len(kw) <= 20 and kw not in seen:
            keywords_list.append(kw)
            seen.add(kw)
            if len(keywords_list) >= 10:
                break
    
    # 确保至少有5个关键词
    if len(keywords_list) < 5:
        # 如果不够，从参数名称中补充
        if parameter_name:
            name_parts = re.split(r'[\(（\)）\s]+', parameter_name)
            for part in name_parts:
                if part and len(part) <= 10 and part not in seen:
                    keywords_list.append(part)
                    seen.add(part)
                    if len(keywords_list) >= 10:
                        break
    
    return keywords_list[:10]  # 最多10个


def update_parameter_keywords(parameter_file: Path, keywords: List[str]) -> bool:
    """
    更新参数文件中的 keywords 字段。
    
    Args:
        parameter_file: 参数文件路径
        keywords: 关键词列表
        
    Returns:
        是否成功更新
    """
    try:
        content = parameter_file.read_text(encoding='utf-8')
        
        # 转义单引号
        keywords_escaped = [k.replace("'", "\\'") for k in keywords]
        keywords_str = ', '.join([f"'{k}'" for k in keywords_escaped])
        replacement = f'keywords=({keywords_str})'
        
        # 查找 keywords= 行（支持多行格式）
        # 匹配格式: keywords=('term1', 'term2') 或 keywords=() 或 keywords=('term1',\n 'term2')
        pattern = r'keywords\s*=\s*\([^)]*\)'
        
        if re.search(pattern, content):
            # 替换现有的 keywords（保持原有格式）
            new_content = re.sub(pattern, replacement, content, flags=re.MULTILINE)
        else:
            # 如果没找到，在 ParameterSpec 中添加（在 tags 之后）
            # 查找 tags= 之后的位置
            spec_pattern = r'(tags\s*=\s*\([^)]*\),)'
            if re.search(spec_pattern, content):
                new_content = re.sub(
                    spec_pattern,
                    rf'\1\n    {replacement},',
                    content,
                    count=1  # 只替换第一个匹配
                )
            else:
                # 尝试在 aliases 之后添加
                aliases_pattern = r'(aliases\s*=\s*\([^)]*\),)'
                if re.search(aliases_pattern, content):
                    new_content = re.sub(
                        aliases_pattern,
                        rf'\1\n    {replacement},',
                        content,
                        count=1
                    )
                else:
                    print(f"警告: 无法在 {parameter_file} 中找到合适的位置插入 keywords")
                    return False
        
        # 写回文件
        parameter_file.write_text(new_content, encoding='utf-8')
        return True
        
    except Exception as e:
        print(f"错误: 更新 {parameter_file} 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数：批量更新所有参数的 keywords。"""
    project_root = Path(__file__).resolve().parent.parent
    parameters_dir = project_root / "pcb_pipeline" / "parameters"
    prompts_dir = project_root / "pcb_pipeline" / "prompts" / "parameters"
    
    # 读取所有参数文件
    parameter_files = sorted(parameters_dir.glob("*.py"))
    parameter_files = [f for f in parameter_files if f.name not in ["__init__.py", "base.py", "spec.py", "parameter_definitions.py"]]
    
    print(f"找到 {len(parameter_files)} 个参数文件")
    
    updated_count = 0
    failed_count = 0
    
    for param_file in parameter_files:
        try:
            # 读取参数文件内容
            content = param_file.read_text(encoding='utf-8')
            
            # 提取参数ID和名称
            param_id_match = re.search(r'parameter_id\s*=\s*["\']([^"\']+)["\']', content)
            name_match = re.search(r'name\s*=\s*["\']([^"\']+)["\']', content)
            
            if not param_id_match:
                print(f"跳过 {param_file.name}: 未找到 parameter_id")
                continue
            
            parameter_id = param_id_match.group(1)
            parameter_name = name_match.group(1) if name_match else ""
            
            # 查找提示词文件
            prompt_file = prompts_dir / f"{parameter_id}.md"
            format_prompt_file = prompts_dir / f"{parameter_id}_format.md"
            
            # 优先使用 format 提示词文件（通常包含更多术语）
            prompt_path = format_prompt_file if format_prompt_file.exists() else prompt_file
            
            # 提取关键词
            keywords = extract_keywords_from_prompt(prompt_path, parameter_name, parameter_id)
            
            # 更新文件
            if update_parameter_keywords(param_file, keywords):
                print(f"[OK] {param_file.name}: {keywords}")
                updated_count += 1
            else:
                print(f"[FAIL] {param_file.name}: 更新失败")
                failed_count += 1
                
        except Exception as e:
            print(f"[ERROR] {param_file.name}: 处理失败 - {e}")
            failed_count += 1
    
    print(f"\n完成！")
    print(f"成功更新: {updated_count}")
    print(f"失败: {failed_count}")


if __name__ == "__main__":
    main()

