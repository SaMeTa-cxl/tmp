Format: Manufacturing Standard (制作标准)
请将结果格式化为 JSON 格式，必须包含以下两个字段：
⦁	"答案": 提取的制作标准完整信息（字符串，按以下规则输出：1. 多个标准用 "，" 分隔；2. 具体标准含 /xx 内容时，空格隔开两个 /xx；3. 包含对应 level 信息；4. 仅需 IPC Class 时只列 class，输出具体标准时不重复 class；5. 未提及则输出 "无"；6. 标准格式举例：IPC-4202A/11 /12，IPC-4552 LEVEL 2，IPC Class 2，01-22-00012）
⦁	"原文出处":  包含原文引用的数组（字符串数组，严格引用与制作标准相关的原文内容，含 "noted" 部分提及的相关内容）
输出示例：
{
"答案": "IPC-4202A/11 /12，IPC-4552 LEVEL 2，IPC Class 3，01-22-00012"（或 "IPC Class 1，IPC Class 2"、"无"）,
"原文出处": ["原文引用 1", "原文引用 2"]
}
请确保输出是有效的 JSON 格式，不要包含任何额外的文本或说明。
The input contains reasoning and extracted value for manufacturing standard.
Input (reasoning from compression stage):
{reasoning_text}