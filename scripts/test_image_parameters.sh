#!/bin/bash
# 测试图片中所有38个参数的脚本

python tests/test_api_manual.py \
  --file-list "test/1.md" \
  --task-name "image_params_test" \
  --parameter-list \
    "PAD to PAD space (um)" \
    "V-cut" \
    "NPTH孔到铜间距(um)" \
    "ENIG金面积(sqft/unit)" \
    "unit/set" \
    "unit size (mm)" \
    "制作标准" \
    "set size (mm)" \
    "Outer LW/LS (um)" \
    "Customer P/N" \
    "字符类型" \
    "Via Pad size (um)" \
    "Material要求" \
    "ENIG最小金厚(um)" \
    "min. Mech drill size (mm)最小机械孔" \
    "Mech drill孔数" \
    "Layer" \
    "Structure" \
    "板翘曲" \
    "Inner copper thickness (um)" \
    "PP类型" \
    "铜箔类型" \
    "绿油类型或颜色要求" \
    "电测条件及参数" \
    "Inner LW/LS (um)" \
    "绿油厚度(um)" \
    "所有槽孔尺寸(um)" \
    "PAD to Line space (um)" \
    "最大PTH通孔孔径(um)" \
    "PTH孔铜厚(um)" \
    "板厚及公差(mm)" \
    "Impedance控制公差" \
    "外形公差" \
    "表面处理类型" \
    "Outer copper thickness (um)" \
    "CCL(硬板材料)类型" \
    "Line to Line space (um)" \
    "min. Mech pad size (mm)最小机械孔对应的最小焊盘要求" \
  --wait

