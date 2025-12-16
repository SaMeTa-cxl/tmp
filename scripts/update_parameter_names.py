"""
Script to update all parameter names to match the image exactly.
"""

from pathlib import Path

project_root = Path(__file__).resolve().parent.parent
params_dir = project_root / "pcb_pipeline" / "parameters"

# Parameter names from the image (exact match with case and format)
PARAMETER_NAMES = {
    "order_type": "订单类型",
    "order_quantity": "订单数量",
    "delivery_method": "交货方式",
    "order_price_type": "订单价格类型",
    "customer_pn": "Customer P/N",
    "layers": "Layer",
    "structure": "Structure",
    "board_thickness_tolerance": "板厚及公差(mm)",
    "board_warpage": "板翘曲",
    "unit_size": "unit size (mm)",
    "set_size": "set size (mm)",
    "unit_per_set": "unit/set",
    "inner_lw_ls": "Inner LW/LS (um)",
    "inner_copper_thickness": "Inner copper thickness (um)",
    "outer_lw_ls": "Outer LW/LS (um)",
    "outer_copper_thickness": "Outer copper thickness (um)",
    "pad_to_pad_space": "PAD to PAD space (um)",
    "pad_to_line_space": "PAD to Line space (um)",
    "line_to_line_space": "Line to Line space (um)",
    "pth_hole_to_copper_spacing": "PTH孔到铜间距(um)",
    "npth_hole_to_copper_spacing": "NPTH孔到铜间距(um)",
    "pth_hole_copper_thickness": "PTH孔铜厚(um)",
    "xout_quantity_requirement": "X-out数量/报废要求",
    "manufacturing_standard": "制作标准",
    "impedance_control_tolerance": "Impedance控制公差",
    "laser_via_size": "Laser via size (um)",
    "via_pad_size": "Via Pad size (um)",
    "laser_via_quantity": "Laser via 数量",
    "min_mech_drill_size": "min. Mech drill size (mm) 最小机械孔",
    "min_mech_pad_size": "min. Mech pad size (mm) 最小机械孔对应的最",
    "mech_drill_hole_count": "Mech drill孔数",
    "surface_finish_type": "表面处理类型",
    "enig_min_gold_thickness": "ENIG最小金厚(um)",
    "enig_gold_area": "ENIG金面积(sqft/unit)",
    "enepig_min_gold_thickness": "ENEPIG最小金厚(um)",
    "enepig_min_pd_thickness": "ENEPIG最小Pd厚(um)",
    "enepig_gold_area": "ENEPIG金面积(sqft/unit)",
    "solder_mask_type_color": "绿油类型或颜色要求",
    "solder_mask_thickness": "绿油厚度(um)",
    "character_type": "字符类型",
    "outline_tolerance": "外形公差",
    "solder_mask_alignment": "绿油对准度要求",
    "layer_to_layer_alignment": "层间对准度要求",
    "max_pth_through_hole_aperture": "最大PTH通孔孔径(um)",
    "all_slot_hole_sizes": "所有槽孔尺寸(um)",
    "msap_layer_count": "mSAP layer 层数",
    "electrical_test_conditions": "电测条件及参数",
    "electrical_test_points": "电测点数(点/unit)",
    "routing_length": "锣程(m/panel)",
    "material_requirements": "Material要求",
    "ccl_type": "CCL(硬板材料)类型",
    "pp_type": "PP类型",
    "copper_foil_type": "铜箔类型",
    "vippo": "VIPPO",
    "copper_filling": "Copper filling",
    "cavity_edge_plating": "Cavity/板边电镀/深度控制锣/深度控制钻",
    "asymmetric_structure": "不对称结构",
    "mixed_material_pressing": "板料混压",
    "special_test_requirements": "特殊测试要求",
    "bevel": "斜边",
    "v_cut": "V-cut",
    "backdrill": "Backdrill",
    "llv_design": "LLV设计",
    "automotive_ts16949": "是否汽车项目或要求TS16949",
}

# Special cases: board_thickness and surface_finish (not in the 64 list, but exist in code)
SPECIAL_PARAMS = {
    "board_thickness": "Board Thickness",  # Keep existing if needed
    "surface_finish": "Surface Finish",  # Keep existing if needed
}


def update_parameter_file(param_id: str, new_name: str) -> None:
    """Update the name field in a parameter file."""
    param_file = params_dir / f"{param_id}.py"
    
    if not param_file.exists():
        print(f"Warning: {param_file} does not exist, skipping")
        return
    
    content = param_file.read_text(encoding="utf-8")
    
    # Update name in ParameterContext
    import re
    pattern1 = rf'(name=")[^"]+(",\s*# ParameterContext)'
    replacement1 = rf'\1{new_name}\2'
    content = re.sub(pattern1, replacement1, content)
    
    # Update name in ParameterSpec
    pattern2 = rf'(name=")[^"]+(",\s*# ParameterSpec)'
    replacement2 = rf'\1{new_name}\2'
    content = re.sub(pattern2, replacement2, content)
    
    # More flexible pattern - find name="..." and replace
    # First, update in ParameterContext
    lines = content.split('\n')
    new_lines = []
    in_context = False
    in_spec = False
    
    for i, line in enumerate(lines):
        if 'ParameterContext(' in line:
            in_context = True
            in_spec = False
        elif 'ParameterSpec(' in line:
            in_context = False
            in_spec = True
        elif in_context and 'name=' in line and 'parameter_id=' not in line:
            # Extract the current name value
            if 'name="' in line:
                new_lines.append(f'        name="{new_name}",')
            elif "name='" in line:
                new_lines.append(f"        name='{new_name}',")
            else:
                new_lines.append(line)
        elif in_spec and 'name=' in line and 'parameter_id=' not in line:
            if 'name="' in line:
                new_lines.append(f'    name="{new_name}",')
            elif "name='" in line:
                new_lines.append(f"    name='{new_name}',")
            else:
                new_lines.append(line)
        else:
            new_lines.append(line)
    
    param_file.write_text('\n'.join(new_lines), encoding="utf-8")
    print(f"Updated {param_id}: {new_name}")


def main():
    """Update all parameter names."""
    updated = 0
    skipped = 0
    
    for param_id, param_name in PARAMETER_NAMES.items():
        param_file = params_dir / f"{param_id}.py"
        if param_file.exists():
            # Read current content
            content = param_file.read_text(encoding="utf-8")
            
            # Replace name in ParameterContext
            import re
            # Pattern to match name="..." in ParameterContext
            pattern1 = r'(def build_\w+_components\(\) -> List\[Component\]:\s+context = ParameterContext\(\s+parameter_id="[^"]+",\s+)name="[^"]+"'
            replacement1 = rf'\1name="{param_name}"'
            content = re.sub(pattern1, replacement1, content, flags=re.MULTILINE)
            
            # Pattern to match name="..." in ParameterSpec
            pattern2 = r'(\w+_SPEC = ParameterSpec\(\s+parameter_id="[^"]+",\s+)name="[^"]+"'
            replacement2 = rf'\1name="{param_name}"'
            content = re.sub(pattern2, replacement2, content, flags=re.MULTILINE)
            
            # More reliable: find and replace line by line
            lines = content.split('\n')
            new_lines = []
            i = 0
            while i < len(lines):
                line = lines[i]
                
                # Check if this is a ParameterContext name line
                if i > 0 and 'ParameterContext(' in lines[i-1] and 'name=' in line and 'parameter_id=' not in line:
                    # Extract indentation
                    indent = len(line) - len(line.lstrip())
                    new_lines.append(' ' * indent + f'name="{param_name}",')
                    i += 1
                    continue
                
                # Check if this is a ParameterSpec name line
                if i > 0 and 'ParameterSpec(' in lines[i-1] and 'name=' in line and 'parameter_id=' not in line:
                    # Extract indentation
                    indent = len(line) - len(line.lstrip())
                    new_lines.append(' ' * indent + f'name="{param_name}",')
                    i += 1
                    continue
                
                new_lines.append(line)
                i += 1
            
            param_file.write_text('\n'.join(new_lines), encoding="utf-8")
            print(f"Updated {param_id}: {param_name}")
            updated += 1
        else:
            print(f"Skipped {param_id}: file not found")
            skipped += 1
    
    print(f"\nUpdated {updated} parameters")
    print(f"Skipped {skipped} parameters")


if __name__ == "__main__":
    main()

