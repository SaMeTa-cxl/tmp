## Format: Cavity/Edge Plating/Depth Control (Cavity/板边电镀/深度控制锣/深度控)

Output format: {format}

请将结果格式化为 JSON 格式，必须包含以下两个字段：
- "答案": 只能是"是"或"否"（字符串，必须严格为这两个值之一）
- "原文出处": 包含原文引用的数组（字符串数组）

**重要约束：**
- "答案"字段的值必须严格为"是"或"否"，不能是其他任何值
- 如果文档中明确提到或描述了该参数，则返回"是"
- 如果文档中未提及或明确表示不存在，则返回"否"

输出示例：
```json
{
  "答案": "是",
  "原文出处": ["原文引用1", "原文引用2"]
}
```

或

```json
{
  "答案": "否",
  "原文出处": []
}
```

请确保输出是有效的 JSON 格式，不要包含任何额外的文本或说明。

The input contains reasoning and extracted value for cavity/edge plating/depth control.

Input (reasoning from compression stage):
{reasoning_text}
