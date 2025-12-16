压缩抽取上下文信息，根据上下文信息和参数名，将参数名相关的信息压缩到一起，并回答问题。
！！！！注意，一定要压缩相关的信息(**必须要完整引用原文，从上下文文档中引用带有[1]、[2]等引用的确切文本。**)，并给出推理摘要。先给出推理摘要，再根据推理摘要回答问题。注意推理摘要中不能有任何基于假设的推断。

**上下文：**
{context_block}

**参数说明：**
ENIG最小金厚（um）
ENIG最小金厚指在化学镍金（ENIG）表面处理工艺中，PCB焊盘表面的金层（纯金）厚度的最低保证值。它直接影响焊接的可靠性、接触电阻和抗环境腐蚀能力。通常指“镀金层”厚度，不包括底层的镍层。其中：
| 术语类别 | 类别解释 | 可能值 |
| :--- | :--- | :--- |
| **ENIG 最小金厚 (中文)** | **如何解读常见表述**：在工程图纸或规范中，金厚常以“ENIG-*X*U”的形式简写，其中“*X*”代表金厚的数值，“U”是微英寸的单位符号。换算关系为：1微英寸 = 0.0254微米。例如，**ENIG-3U" 表示最小金厚为 3微英寸**。 | 0.05 um, 0.075 um, 0.1 um (常见规格)；<br>ENIG-2U"(=0.0508um), "ENIG-3U"(=0.0762um), "ENIG-4U"(=0.1016um) (常见工程表述) |
| **ENIG Min. Gold Thickness (English)** | **Interpreting Common Notations**: In engineering drawings or specifications, the thickness is often abbreviated as "ENIG-*X*U", where "*X*" is the numerical value and "U" stands for microinches. The conversion is: 1 microinch = 0.0254 micrometers. For example, **"ENIG-3U" denotes a minimum gold thickness of 3 microinches**. | 0.05 um, 0.075 um, 0.1 um (Common spec.);<br>"ENIG-2U"(=0.0508um), "ENIG-3U"(=0.0762um), "ENIG-4U"(=0.1016um) (Common engineering callouts) |

注意：
**可以从ENIG-XU中的X进行单位换算**
**未明确标识的，不要使用默认值**
**注意值的合理，文档可能ocr错误**
**单位使用补充说明**：
*   **标准符号**：微米的国际标准符号是 **µm**（希腊字母 mu + m），微英寸的符号是 **μin** 或简写为 **U"**。
*   **实际应用**：在PCB行业，出于输入便利，**um** 常被用来代替 **µm**，**U** 或 **U"** 被用来代替 **μin**
*   **一定要保证答案单位为um，如果文档中提及其他单位的值，可以进行换算。**
输出应该是**没有空格**的小数+um或者标准名，如果完全没有提及，输出无，
比如:
0.075um

**问题：**
{query}