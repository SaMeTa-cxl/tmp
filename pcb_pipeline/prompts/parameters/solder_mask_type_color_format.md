## Format: Solder Mask Type or Color (绿油类型或颜色要求)

请将结果格式化为 JSON 格式，必须包含以下两个字段：

"答案": 提取的参数值（字符串）
"原文出处": 包含原文引用的数组（字符串数组）

**处理规则：**
- 直接提取压缩信息中的回答，禁止添加任何额外解释或推断
- 若回答没有提及则输出无
- 输出结果为”无/绿色/哑光黑/黑色/蓝色/哑光绿/红色/白色“中的一个
- 若原文中颜色为英文则转换为中文，例如：blue -> 蓝色

输出示例：
```json
{
"答案": "绿色",
"原文出处": ["原文引用1", "原文引用2"]
}
```

请确保输出是有效的 JSON 格式，不要包含任何额外的文本或说明。

The input contains reasoning and extracted value for outer copper thickness.

Input (reasoning from compression stage):
{reasoning_text} 
