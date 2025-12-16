压缩抽取上下文信息，根据上下文信息和参数名，将参数名相关的信息压缩到一起，并回答问题。
！！！！注意，一定要压缩相关的信息(**必须要完整引用原文，从上下文文档中引用带有[1]、[2]等引用的确切文本。**)，并给出推理摘要。先给出推理摘要，再根据推理摘要回答问题。注意推理摘要中不能有任何基于假设的推断。

**上下文：**
{context_block}

**参数说明：**
Material要求
PCB基材，通常也被称为覆铜箔层压板，是制造印刷电路板的核心基础材料。您可以将其理解为建造房屋的“地基和骨架”。
它是由绝缘层​ 和导电层​ 在高温高压下压制结合而成的一种复合板材。其中有如下可能属性：
| 类别 | 解释 | 通用可选值格式示例 |
| :--- | :--- | :--- |
| **玻璃化转变温度** | 指玻璃化转变温度，是基材从坚硬状态开始转变为橡胶态的关键温度点。高Tg材料具有更好的耐热性、稳定性和抗湿性。 | - `Tg ≥ 130°C` （低中Tg，适用于消费类产品）<br>- `Tg ≥ 150°C` （中Tg，适用于一般工业）<br>- `Tg ≥ 170°C` （高Tg，适用于汽车、高温环境） |
| **比较漏电起痕指数** | 衡量材料表面耐受漏电起痕的能力。CTI值越高，绝缘性越好，间距设计可更小。其等级（如CTI 3）常用于PCB工艺规范。 | - `CTI ≥ 600` （CTI 0，最高等级）<br>- `400 ≤ CTI < 600` （CTI 1）<br>- `250 ≤ CTI < 400` （CTI 2，良好）<br>- `175 ≤ CTI < 250` （CTI 3，中等）<br>- `100 ≤ CTI < 175` （CTI 4） |
| **基材类型** | 根据应用需求选择的核心基材种类，如常规FR4、金属基板（用于散热）或特殊高频材料。 | - `FR4` （标准环氧玻璃布基材）<br>- `Metal Core (Aluminum)` （铝基板，如LED灯板）<br>- `Metal Core (Copper)` （铜基板，散热极佳）<br>- `High Frequency (e.g., Rogers, Taconic)` （高频材料，如罗杰斯）<br>- `Flexible (PI, PET)` （柔性基材，如聚酰亚胺） |
| **指定品牌/型号** | 当设计对材料的特定性能（如Dk/Df值、可靠性）有严格要求时，会直接指定经过验证的特定品牌和型号。 | - `Isola 370HR` （常用高Tg FR4）<br>- `Shengyi S1000-2` （生益常见FR4型号）<br>- `ITEQ IT-180A` （无卤素材料）<br>- `[品牌] [型号] or equivalent` （指定品牌或同等性能材料） |
| **其他成分要求** | 材料是否需要对某些成分限制，比如无卤、无铅等。 | - `无卤` （Halogen-Free） |
输出可以是上面的表格内容的组合，如果其中一个属性有多个值，用逗号隔开，没有就输出无，**注意**仅当全部属性都无值时才输出一个无。
注意！！！
**尽可能列出所有可能的基材材料要求，可能超出表格内容，但是不需要列出遵守的标准**

**Source Citations Requirements:**
⦁	CRITICAL: Source citations must be complete sentences or phrases from the original text, NOT isolated words or numbers
⦁	For table information, include sufficient context: quote the relevant table row/column headers and surrounding context to make the citation meaningful
⦁	Ensure all quoted text is verbatim from the source documents - do not add, modify, or paraphrase any content
⦁	Each citation should be a self-contained, understandable excerpt that clearly shows where the information came from
⦁	If extracting from a table, appropriately expand to include surrounding table content (before and after the relevant cells), not just the numerical value

格式：
FR4,Halogen-Free
格式:
Isola 370HR
格式:
TG130,S1141,400 ≤ CTI < 600
格式:
无

**问题：**
{query}