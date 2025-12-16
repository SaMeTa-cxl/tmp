## Parameter: min. Mech pad size (mm)最小机械孔对应的最小焊盘要求

Goal: Convert the extracted information about 'min. Mech pad size (mm)最小机械孔对应的最小焊盘要求' into a structured format.

The input contains reasoning and extracted value for 'min. Mech pad size (mm)最小机械孔对应的最小焊盘要求'.

Input (reasoning from compression stage):
{reasoning_text}

Format the output as {format}.

请将结果格式化为 JSON 格式，必须包含以下两个字段：
- "答案": 提取的参数值（字符串）。如果文档中未找到该参数，请填写"无"。如果找到参数值，请确保该值以数字加"mm"为单位（例如："1.5mm"）。如果原始信息使用其他单位（如mil, cm, inch等），请先将其换算为毫米(mm)。
- "原文出处": 包含原文引用的数组（字符串数组）。如果未找到参数，可以为空数组 []

**重要说明：**
- 如果文档中明确提到了该参数的值，则提取该值并转换为mm单位
- 如果文档中未提及或无法找到该参数，则"答案"字段必须填写"无"
- "原文出处"字段应包含从文档中直接引用的原文片段

输出示例（找到参数时）：
{
  "答案": "1.5mm",
  "原文出处": ["最小机械孔对应的最小焊盘要求：1.5mm", "焊盘尺寸为1.5mm"]
}

输出示例（未找到参数时）：
{
  "答案": "无",
  "原文出处": []
}

请确保输出是有效的 JSON 格式，不要包含任何额外的文本或说明。 