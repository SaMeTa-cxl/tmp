## Format: 所有槽孔尺寸（um）

Output format: {format}

请将结果格式化为 JSON 格式，必须包含以下两个字段：

"答案": 提取的参数值（字符串）
"原文出处": 包含原文引用的数组（字符串数组）

**处理规则：**
- 若压缩信息中出现关于尺寸的数值和单位，提取该数值（浮点）和单位，并将单位统一转换为微米 (um)，输出格式为 "数值um"（例如：3200um）
- **重要约束**：如果所有槽孔的尺寸相同，则只输出一个数字即可，不需要重复列出。例如：如果有3个槽孔都是3200um，则输出"3200um"，而不是"3200um, 3200um, 3200um"
- 若压缩信息中明确表示无法回答槽孔尺寸或未提供槽孔尺寸信息，则答案为 "无"
- 单位换算标准：1 inch = 25400um, 1 mil = 25.4um, 1 mm = 1000um

输出示例：
```json
{
"答案": "32um",
"原文出处": ["原文引用1", "原文引用2"]
}
```

请确保输出是有效的 JSON 格式，不要包含任何额外的文本或说明。

The input contains reasoning and extracted value for outer copper thickness.

Input (reasoning from compression stage):
{reasoning_text} 