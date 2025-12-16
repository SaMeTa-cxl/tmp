"""
Direct script to create all 64 parameter files without importing the module.
"""

from pathlib import Path

# Project root
project_root = Path(__file__).resolve().parent.parent
params_dir = project_root / "pcb_pipeline" / "parameters"
prompts_dir = project_root / "pcb_pipeline" / "prompts" / "parameters"

# Ensure directories exist
params_dir.mkdir(parents=True, exist_ok=True)
prompts_dir.mkdir(parents=True, exist_ok=True)

# All 64 parameters from the image
# Format: (parameter_id, chinese_name, english_name, description, tags)
ALL_PARAMETERS = [
    ("order_type", "订单类型", "Order Type", "Order type classification", ("order",)),
    ("order_quantity", "订单数量", "Order Quantity", "Total order quantity", ("order",)),
    ("delivery_method", "交货方式", "Delivery Method", "Delivery method specification", ("order",)),
    ("order_price_type", "订单价格类型", "Order Price Type", "Order price type classification", ("order",)),
    ("customer_pn", "Customer P/N", "Customer Part Number", "Customer part number", ("order",)),
    ("layers", "Layer", "Layer Count", "Total number of layers in the PCB stack-up", ("structure", "stackup")),  # Exists
    ("structure", "Structure", "PCB Structure", "PCB structure type", ("structure",)),
    ("board_thickness_tolerance", "板厚及公差(mm)", "Board Thickness and Tolerance", "Board thickness and tolerance in mm", ("structure",)),
    ("board_warpage", "板翘曲", "Board Warpage", "Board warpage specification", ("structure",)),
    ("unit_size", "unit size (mm)", "Unit Size", "Unit size in mm", ("dimensions",)),
    ("set_size", "set size (mm)", "Set Size", "Set size in mm", ("dimensions",)),
    ("unit_per_set", "unit/set", "Units Per Set", "Number of units per set", ("dimensions",)),
    ("inner_lw_ls", "Inner LW/LS (um)", "Inner Line Width/Line Space", "Inner line width and line space in um", ("routing",)),
    ("inner_copper_thickness", "Inner copper thickness (um)", "Inner Copper Thickness", "Inner copper thickness in um", ("routing",)),
    ("outer_lw_ls", "Outer LW/LS (um)", "Outer Line Width/Line Space", "Outer line width and line space in um", ("routing",)),
    ("outer_copper_thickness", "Outer copper thickness (um)", "Outer Copper Thickness", "Outer copper thickness in um", ("routing",)),
    ("pad_to_pad_space", "PAD to PAD space (um)", "PAD to PAD Space", "PAD to PAD space in um", ("routing",)),
    ("pad_to_line_space", "PAD to Line space (um)", "PAD to Line Space", "PAD to Line space in um", ("routing",)),
    ("line_to_line_space", "Line to Line space (um)", "Line to Line Space", "Line to Line space in um", ("routing",)),
    ("pth_hole_to_copper_spacing", "PTH孔到铜间距(um)", "PTH Hole to Copper Spacing", "PTH hole to copper spacing in um", ("holes",)),
    ("npth_hole_to_copper_spacing", "NPTH孔到铜间距(um)", "NPTH Hole to Copper Spacing", "NPTH hole to copper spacing in um", ("holes",)),
    ("pth_hole_copper_thickness", "PTH孔铜厚(um)", "PTH Hole Copper Thickness", "PTH hole copper thickness in um", ("holes",)),
    ("xout_quantity_requirement", "X-out数量/报废要求", "X-out Quantity/Scrap Requirements", "X-out quantity and scrap requirements", ("quality",)),
    ("manufacturing_standard", "制作标准", "Manufacturing Standard", "Manufacturing standard specification", ("quality",)),
    ("impedance_control_tolerance", "Impedance控制公差", "Impedance Control Tolerance", "Impedance control tolerance", ("electrical",)),
    ("laser_via_size", "Laser via size (um)", "Laser Via Size", "Laser via size in um", ("holes", "vias")),
    ("via_pad_size", "Via Pad size (um)", "Via Pad Size", "Via pad size in um", ("holes", "vias")),
    ("laser_via_quantity", "Laser via 数量", "Laser Via Quantity", "Laser via quantity", ("holes", "vias")),
    ("min_mech_drill_size", "min. Mech drill size (mm)", "Minimum Mechanical Drill Size", "Minimum mechanical drill size in mm", ("holes",)),
    ("min_mech_pad_size", "min. Mech pad size (mm)", "Minimum Mechanical Pad Size", "Minimum mechanical pad size in mm", ("holes",)),
    ("mech_drill_hole_count", "Mech drill孔数", "Mechanical Drill Hole Count", "Mechanical drill hole count", ("holes",)),
    ("surface_finish_type", "表面处理类型", "Surface Treatment Type", "Surface treatment/finish type", ("materials",)),  # Note: surface_finish exists
    ("enig_min_gold_thickness", "ENIG最小金厚(um)", "ENIG Minimum Gold Thickness", "ENIG minimum gold thickness in um", ("materials", "surface_finish")),
    ("enig_gold_area", "ENIG金面积(sqft/unit)", "ENIG Gold Area", "ENIG gold area in sqft/unit", ("materials", "surface_finish")),
    ("enepig_min_gold_thickness", "ENEPIG最小金厚(um)", "ENEPIG Minimum Gold Thickness", "ENEPIG minimum gold thickness in um", ("materials", "surface_finish")),
    ("enepig_min_pd_thickness", "ENEPIG最小Pd厚(um)", "ENEPIG Minimum Palladium Thickness", "ENEPIG minimum Palladium thickness in um", ("materials", "surface_finish")),
    ("enepig_gold_area", "ENEPIG金面积(sqft/unit)", "ENEPIG Gold Area", "ENEPIG gold area in sqft/unit", ("materials", "surface_finish")),
    ("solder_mask_type_color", "绿油类型或颜色要求", "Solder Mask Type or Color", "Solder mask type or color requirements", ("materials",)),
    ("solder_mask_thickness", "绿油厚度(um)", "Solder Mask Thickness", "Solder mask thickness in um", ("materials",)),
    ("character_type", "字符类型", "Character Type", "Character type / Legend type", ("materials",)),
    ("outline_tolerance", "外形公差", "Outline Tolerance", "Outline tolerance specification", ("dimensions",)),
    ("solder_mask_alignment", "绿油对准度要求", "Solder Mask Alignment", "Solder mask alignment requirements", ("quality",)),
    ("layer_to_layer_alignment", "层间对准度要求", "Layer-to-Layer Alignment", "Layer-to-layer alignment requirements", ("quality",)),
    ("max_pth_through_hole_aperture", "最大PTH通孔孔径(um)", "Maximum PTH Through-Hole Aperture", "Maximum PTH through-hole aperture in um", ("holes",)),
    ("all_slot_hole_sizes", "所有槽孔尺寸(um)", "All Slot Hole Sizes", "All slot hole sizes in um", ("holes",)),
    ("msap_layer_count", "mSAP layer 层数", "mSAP Layer Count", "mSAP layer count", ("structure",)),
    ("electrical_test_conditions", "电测条件及参数", "Electrical Test Conditions", "Electrical test conditions and parameters", ("testing",)),
    ("electrical_test_points", "电测点数(点/unit)", "Electrical Test Points", "Electrical test points (points/unit)", ("testing",)),
    ("routing_length", "锣程(m/panel)", "Routing Length", "Routing length in m/panel", ("manufacturing",)),
    ("material_requirements", "Material要求", "Material Requirements", "Material requirements specification", ("materials",)),
    ("ccl_type", "CCL(硬板材料)类型", "CCL Type", "CCL (rigid board material) type", ("materials",)),
    ("pp_type", "PP类型", "PP Type", "PP type (Prepreg type)", ("materials",)),
    ("copper_foil_type", "铜箔类型", "Copper Foil Type", "Copper foil type", ("materials",)),
    ("vippo", "VIPPO", "VIPPO", "VIPPO (Via in Pad Plated Over)", ("manufacturing",)),
    ("copper_filling", "Copper filling", "Copper Filling", "Copper filling specification", ("manufacturing",)),
    ("cavity_edge_plating", "Cavity/板边电镀/深度控制锣/深度控", "Cavity/Edge Plating/Depth Control", "Cavity/Edge plating/Depth controlled routing/Depth control", ("manufacturing",)),
    ("asymmetric_structure", "不对称结构", "Asymmetric Structure", "Asymmetric structure specification", ("structure",)),
    ("mixed_material_pressing", "板料混压", "Mixed Material Pressing", "Mixed material pressing specification", ("materials",)),
    ("special_test_requirements", "特殊测试要求", "Special Test Requirements", "Special test requirements", ("testing",)),
    ("bevel", "斜边", "Bevel", "Bevel specification", ("manufacturing",)),
    ("v_cut", "V-cut", "V-cut", "V-cut specification", ("manufacturing",)),
    ("backdrill", "Backdrill", "Backdrill", "Backdrill specification", ("manufacturing",)),
    ("llv_design", "LLV设计", "LLV Design", "LLV design specification", ("design",)),
    ("automotive_ts16949", "是否汽车项目或要求TS16949", "Automotive/TS16949", "Is it an automotive project or requires TS16949", ("certification",)),
]

# Skip existing parameters
EXISTING_PARAMS = {"layers", "board_thickness", "surface_finish"}


def generate_param_file(param_id, chinese_name, english_name, description, tags):
    """Generate Python parameter file."""
    var_name = param_id.upper().replace("-", "_") + "_SPEC"
    tags_str = str(tags).replace("'", '"')
    
    return f'''from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "{param_id}.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "{param_id}_format.md"
)


def build_{param_id}_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="{param_id}",
        name="{english_name}",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("{param_id}",),
        output_format="markdown",
        tags={tags},
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


{var_name} = ParameterSpec(
    parameter_id="{param_id}",
    name="{english_name}",
    description="{description}",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags={tags},
    keywords=(),
    component_factory=build_{param_id}_components,
)
'''


def generate_compression_prompt(param_id, chinese_name, english_name):
    """Generate compression prompt."""
    return f'''## Parameter: {english_name} ({chinese_name})

Goal: Extract the {english_name.lower()} information from the provided context.

Instructions:
- Look for explicit mentions of {english_name.lower()} in the context documents
- Check relevant sections, tables, or specifications
- Extract the specific value or requirement
- Note any units or tolerances if applicable

Your response should include:
1. **Reasoning Process**: Explain how you identified the information, what clues you found, and any ambiguities you encountered
2. **Source Citations**: Quote the exact text from the context documents with citations like [1], [2], etc.
3. **Extracted Value**: State the value you found, or indicate if it's unclear/not found

Do not format as JSON - provide clear, natural language reasoning with citations.
'''


def generate_format_prompt(param_id, chinese_name, english_name):
    """Generate format prompt."""
    return f'''## Format: {english_name} ({chinese_name})

Format the extracted {english_name.lower()} information into a clear, structured output.

The input contains reasoning and extracted value for {english_name.lower()}.

Please format this information as a markdown table or structured text that clearly presents:
- The extracted value
- Any relevant units or specifications
- Source references if available

Keep the output concise and well-organized.
'''


def main():
    """Generate all parameter files."""
    generated = 0
    skipped = 0
    
    for param_id, chinese_name, english_name, description, tags in ALL_PARAMETERS:
        if param_id in EXISTING_PARAMS:
            print(f"Skipping existing: {param_id}")
            skipped += 1
            continue
        
        # Generate Python file
        param_file = params_dir / f"{param_id}.py"
        param_content = generate_param_file(param_id, chinese_name, english_name, description, tags)
        param_file.write_text(param_content, encoding="utf-8")
        print(f"Generated: {param_file.name}")
        
        # Generate compression prompt
        compression_prompt = prompts_dir / f"{param_id}.md"
        compression_content = generate_compression_prompt(param_id, chinese_name, english_name)
        compression_prompt.write_text(compression_content, encoding="utf-8")
        
        # Generate format prompt
        format_prompt = prompts_dir / f"{param_id}_format.md"
        format_content = generate_format_prompt(param_id, chinese_name, english_name)
        format_prompt.write_text(format_content, encoding="utf-8")
        
        generated += 1
    
    print(f"\nGenerated {generated} new parameters ({generated * 3} files)")
    print(f"Skipped {skipped} existing parameters")
    print(f"Total: {len(ALL_PARAMETERS)} parameters")


if __name__ == "__main__":
    main()

