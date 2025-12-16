"""
Parameter registry for PCB extraction pipeline.

Each parameter defines its own prompt templates and component factory, allowing the
system to scale from a handful of fields to the full set of 64 parameters.
"""

from .spec import ParameterSpec
from .all_slot_hole_sizes import ALL_SLOT_HOLE_SIZES_SPEC
from .asymmetric_structure import ASYMMETRIC_STRUCTURE_SPEC
from .automotive_ts16949 import AUTOMOTIVE_TS16949_SPEC
from .backdrill import BACKDRILL_SPEC
from .bevel import BEVEL_SPEC
from .board_thickness_tolerance import BOARD_THICKNESS_TOLERANCE_SPEC
from .board_warpage import BOARD_WARPAGE_SPEC
from .cavity_edge_plating import CAVITY_EDGE_PLATING_SPEC
from .ccl_type import CCL_TYPE_SPEC
from .character_type import CHARACTER_TYPE_SPEC
from .copper_filling import COPPER_FILLING_SPEC
from .copper_foil_type import COPPER_FOIL_TYPE_SPEC
from .customer_pn import CUSTOMER_PN_SPEC
from .delivery_method import DELIVERY_METHOD_SPEC
from .electrical_test_conditions import ELECTRICAL_TEST_CONDITIONS_SPEC
from .electrical_test_points import ELECTRICAL_TEST_POINTS_SPEC
from .enepig_gold_area import ENEPIG_GOLD_AREA_SPEC
from .enepig_min_gold_thickness import ENEPIG_MIN_GOLD_THICKNESS_SPEC
from .enepig_min_pd_thickness import ENEPIG_MIN_PD_THICKNESS_SPEC
from .enig_gold_area import ENIG_GOLD_AREA_SPEC
from .enig_min_gold_thickness import ENIG_MIN_GOLD_THICKNESS_SPEC
from .impedance_control_tolerance import IMPEDANCE_CONTROL_TOLERANCE_SPEC
from .inner_copper_thickness import INNER_COPPER_THICKNESS_SPEC
from .inner_lw_ls import INNER_LW_LS_SPEC
from .laser_via_quantity import LASER_VIA_QUANTITY_SPEC
from .laser_via_size import LASER_VIA_SIZE_SPEC
from .layer_to_layer_alignment import LAYER_TO_LAYER_ALIGNMENT_SPEC
from .layers import LAYERS_SPEC
from .line_to_line_space import LINE_TO_LINE_SPACE_SPEC
from .llv_design import LLV_DESIGN_SPEC
from .manufacturing_standard import MANUFACTURING_STANDARD_SPEC
from .material_requirements import MATERIAL_REQUIREMENTS_SPEC
from .max_pth_through_hole_aperture import MAX_PTH_THROUGH_HOLE_APERTURE_SPEC
from .mech_drill_hole_count import MECH_DRILL_HOLE_COUNT_SPEC
from .min_mech_drill_size import MIN_MECH_DRILL_SIZE_SPEC
from .min_mech_pad_size import MIN_MECH_PAD_SIZE_SPEC
from .mixed_material_pressing import MIXED_MATERIAL_PRESSING_SPEC
from .msap_layer_count import MSAP_LAYER_COUNT_SPEC
from .npth_hole_to_copper_spacing import NPTH_HOLE_TO_COPPER_SPACING_SPEC
from .order_price_type import ORDER_PRICE_TYPE_SPEC
from .order_quantity import ORDER_QUANTITY_SPEC
from .order_type import ORDER_TYPE_SPEC
from .outer_copper_thickness import OUTER_COPPER_THICKNESS_SPEC
from .outer_lw_ls import OUTER_LW_LS_SPEC
from .outline_tolerance import OUTLINE_TOLERANCE_SPEC
from .pad_to_line_space import PAD_TO_LINE_SPACE_SPEC
from .pad_to_pad_space import PAD_TO_PAD_SPACE_SPEC
from .pp_type import PP_TYPE_SPEC
from .pth_hole_copper_thickness import PTH_HOLE_COPPER_THICKNESS_SPEC
from .pth_hole_to_copper_spacing import PTH_HOLE_TO_COPPER_SPACING_SPEC
from .routing_length import ROUTING_LENGTH_SPEC
from .set_size import SET_SIZE_SPEC
from .solder_mask_alignment import SOLDER_MASK_ALIGNMENT_SPEC
from .solder_mask_thickness import SOLDER_MASK_THICKNESS_SPEC
from .solder_mask_type_color import SOLDER_MASK_TYPE_COLOR_SPEC
from .special_test_requirements import SPECIAL_TEST_REQUIREMENTS_SPEC
from .structure import STRUCTURE_SPEC
from .surface_finish_type import SURFACE_FINISH_TYPE_SPEC
from .unit_per_set import UNIT_PER_SET_SPEC
from .unit_size import UNIT_SIZE_SPEC
from .v_cut import V_CUT_SPEC
from .via_pad_size import VIA_PAD_SIZE_SPEC
from .vippo import VIPPO_SPEC
from .xout_quantity_requirement import XOUT_QUANTITY_REQUIREMENT_SPEC

PARAMETER_SPECS: tuple[ParameterSpec, ...] = (
    ALL_SLOT_HOLE_SIZES_SPEC,
    ASYMMETRIC_STRUCTURE_SPEC,
    AUTOMOTIVE_TS16949_SPEC,
    BACKDRILL_SPEC,
    BEVEL_SPEC,
    BOARD_THICKNESS_TOLERANCE_SPEC,
    BOARD_WARPAGE_SPEC,
    CAVITY_EDGE_PLATING_SPEC,
    CCL_TYPE_SPEC,
    CHARACTER_TYPE_SPEC,
    COPPER_FILLING_SPEC,
    COPPER_FOIL_TYPE_SPEC,
    CUSTOMER_PN_SPEC,
    DELIVERY_METHOD_SPEC,
    ELECTRICAL_TEST_CONDITIONS_SPEC,
    ELECTRICAL_TEST_POINTS_SPEC,
    ENEPIG_GOLD_AREA_SPEC,
    ENEPIG_MIN_GOLD_THICKNESS_SPEC,
    ENEPIG_MIN_PD_THICKNESS_SPEC,
    ENIG_GOLD_AREA_SPEC,
    ENIG_MIN_GOLD_THICKNESS_SPEC,
    IMPEDANCE_CONTROL_TOLERANCE_SPEC,
    INNER_COPPER_THICKNESS_SPEC,
    INNER_LW_LS_SPEC,
    LASER_VIA_QUANTITY_SPEC,
    LASER_VIA_SIZE_SPEC,
    LAYER_TO_LAYER_ALIGNMENT_SPEC,
    LAYERS_SPEC,
    LINE_TO_LINE_SPACE_SPEC,
    LLV_DESIGN_SPEC,
    MANUFACTURING_STANDARD_SPEC,
    MATERIAL_REQUIREMENTS_SPEC,
    MAX_PTH_THROUGH_HOLE_APERTURE_SPEC,
    MECH_DRILL_HOLE_COUNT_SPEC,
    MIN_MECH_DRILL_SIZE_SPEC,
    MIN_MECH_PAD_SIZE_SPEC,
    MIXED_MATERIAL_PRESSING_SPEC,
    MSAP_LAYER_COUNT_SPEC,
    NPTH_HOLE_TO_COPPER_SPACING_SPEC,
    ORDER_PRICE_TYPE_SPEC,
    ORDER_QUANTITY_SPEC,
    ORDER_TYPE_SPEC,
    OUTER_COPPER_THICKNESS_SPEC,
    OUTER_LW_LS_SPEC,
    OUTLINE_TOLERANCE_SPEC,
    PAD_TO_LINE_SPACE_SPEC,
    PAD_TO_PAD_SPACE_SPEC,
    PP_TYPE_SPEC,
    PTH_HOLE_COPPER_THICKNESS_SPEC,
    PTH_HOLE_TO_COPPER_SPACING_SPEC,
    ROUTING_LENGTH_SPEC,
    SET_SIZE_SPEC,
    SOLDER_MASK_ALIGNMENT_SPEC,
    SOLDER_MASK_THICKNESS_SPEC,
    SOLDER_MASK_TYPE_COLOR_SPEC,
    SPECIAL_TEST_REQUIREMENTS_SPEC,
    STRUCTURE_SPEC,
    SURFACE_FINISH_TYPE_SPEC,
    UNIT_PER_SET_SPEC,
    UNIT_SIZE_SPEC,
    V_CUT_SPEC,
    VIA_PAD_SIZE_SPEC,
    VIPPO_SPEC,
    XOUT_QUANTITY_REQUIREMENT_SPEC,
)

PARAMETER_MAP = {spec.parameter_id: spec for spec in PARAMETER_SPECS}

__all__ = ["ParameterSpec", "PARAMETER_SPECS", "PARAMETER_MAP"]
