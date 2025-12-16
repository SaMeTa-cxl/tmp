## Format: Solder Mask Thickness (绿油厚度(um))
请将结果格式化为 JSON 格式，必须包含以下两个字段：

"答案": 提取的参数值（字符串）
"原文出处": 包含原文引用的数组（字符串数组）

**处理规则：**
- 直接提取压缩信息中的回答，禁止添加任何额外解释或推断
- 若回答没有提及则输出无
- 通常回答为必需或非必需.
- 答案规范："数值（统一换算成um后的结果）
若原文提供的是标准名，则需转换为标准对应的绿油厚度um值，若无法查到对应标准的值，则标注为"无"
例如：10um
输出示例：
```json
{
"答案": "10um",
"原文出处": ["原文引用1", "原文引用2"]
}
```

请确保输出是有效的 JSON 格式，不要包含任何额外的文本或说明。

The input contains reasoning and extracted value for outer copper thickness.

Input (reasoning from compression stage):
{reasoning_text} 


