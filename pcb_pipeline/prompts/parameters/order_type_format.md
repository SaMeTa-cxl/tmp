## Format: Order Type (订单类型)

Output format: {format}

请将结果格式化为 JSON 格式，必须包含以下两个字段：
- "答案": 提取的参数值（字符串）。如果文档中未找到该参数，请填写"无"
- "原文出处": 包含原文引用的数组（字符串数组）。如果未找到参数，可以为空数组 []

**重要说明：**
- 如果文档中明确提到了该参数的值，则提取该值
- 如果文档中未提及或无法找到该参数，则"答案"字段必须填写"无"
- "原文出处"字段应包含从文档中直接引用的原文片段

输出示例（找到参数时）：
{
  "答案": "批量订单",
  "原文出处": ["订单类型：批量订单", "采用批量订单方式"]
}

输出示例（未找到参数时）：
{
  "答案": "无",
  "原文出处": []
}

请确保输出是有效的 JSON 格式，不要包含任何额外的文本或说明。

The input contains reasoning and extracted value for order type.

Input (reasoning from compression stage):
{reasoning_text}


