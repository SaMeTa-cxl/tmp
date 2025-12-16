
根据参数名，和答案格式从推理摘要中抽取出问题，不回复其他字符。
## 参数名：
表面处理类型
## 说明：
PCB的表面处理是印制电路板制造中非常关键的一环，它是在PCB的裸露铜焊盘上进行一系列加工，目的是保护铜层不被氧化，并确保在后续组装中能实现良好的焊接效果，其中：
| 术语类别 | 类别解释 | 可能值 |
| :--- | :--- | :--- |
| **表面处理类型 (中文)** | **如何解读常见表述**：在PCB的生产文件、规格书或采购规范中，表面处理类型通常以其英文缩写或中文名称指定。例如，**"无铅喷锡" 与 "HASL-LF" 含义完全相同**，指的是符合环保要求的无铅热风整平工艺。 | HASL（有铅喷锡），HASL-LF / 无铅喷锡，OSP，ENIG / 化金 / 化学镍金，ENEPIG / 化学镍钯金，ImAg / 沉银，ImSn / 沉锡 |
| **Surface Finish Type (English)** | **Interpreting Common Notations**: In PCB fabrication files, specifications, or procurement documents, the surface finish type is typically specified by its English abbreviation or full name. For instance, **"HASL-LF" is synonymous with "Lead-free HASL"**, referring to the lead-free Hot Air Solder Leveling process compliant with environmental regulations. | HASL (Lead-bearing), HASL-LF (Lead-free), OSP, ENIG (Electroless Nickel Immersion Gold), ENEPIG (Electroless Nickel Electroless Palladium Immersion Gold), ImAg (Immersion Silver), ImSn (Immersion Tin) |
注意：
**中英文转换约束**：文档中可能出现中文标注（如"喷锡"、"沉金"等），但答案中必须使用对应的英文标注。请参考以下中英文对照表进行转换：

| 中文标注 | 英文标注（答案格式） |
| :--- | :--- |
| 喷锡 | HASL |
| 沉锡 | ISn |
| 沉金 | ENIG |
| OSP | OSP |
| 沉银 | ImAg |
| 化学镀钯浸金 | ENEPIG |
| 电镀硬金 | Hard Au |
| 无铅喷锡 | HASL-LF |
| 沉金 + OSP | ENIG/OSP |
| 沉金 + 镀金 | ENIG+EG |
| 沉银 + 镀金 | ImAg+EG |
| 化学镀钯浸金 + OSP | ENEPIG/OSP |
| OSP + 镀金 | OSP+EG |

**重要**：
- 如果文档中使用中文标注（如"喷锡"、"沉金"等），必须转换为对应的英文标注（如"HASL"、"ENIG"等）
- 答案中只提供英文内容，不要包含中文
- 如果有多个值需要列出全部，重复的以最佳表述为优先合并，比如 ENIG / 化金 / 化学镍金 合并为 ENIG
- 组合类型使用 "/" 或 "+" 连接，如 ENIG/OSP 或 ENIG+EG

格式参考如下：
HASL-LF
或者：
ENIG/OSP
或者：
无
## 推理摘要：
{reasoning_text}
## 答案格式，一个json字典(不需要其他额外内容)：
{{
  "答案": "提取的参数值",
  "原文出处": ["原文引用1", "原文引用2"]
}}
比如：
{{
  "答案": "HASL-LF",
  "原文出处": ["[1] 印制电路板（PCB）的表面处理类型中，HASL-LF 是指无铅热风整平工艺。"]
}}
比如：
{{
  "答案": "ENIG/OSP",
  "原文出处": ["[1] 印制电路板（PCB）的表面处理类型中，ENIG/OSP 是指化金/化学镍金与_OSP（_OSP 是指_OSP 表面处理）的组合工艺。"]
}}