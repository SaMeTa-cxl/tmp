压缩抽取上下文信息，根据上下文信息和参数名，将参数名相关的信息压缩到一起，并回答问题。
！！！！注意，一定要压缩相关的信息(**必须要完整引用原文，从上下文文档中引用带有[1]、[2]等引用的确切文本。**)，并给出推理摘要。先给出推理摘要，再根据推理摘要回答问题。注意推理摘要中不能有任何基于假设的推断。

**上下文：**
{context_block}

**参数说明：**
Via Pad size(um)
PCB板上的Via Pad size(um)指的是过孔焊盘尺寸。过孔是用于连接不同电路层的金属化钻孔。其中：
| **术语类别** | **类别解释** | **可能值** |
| :--- | :--- | :--- |
| **过孔类型** | 指过孔所连接的电路板层别，是决定过孔功能和工艺复杂性的首要因素。 | **通孔**（从顶层钻通到底层）、**盲孔**（从表层连接到内层，如1-2层）、**埋孔**（连接两个或多个内层，如3-4层）。 |
| **Via Type** | Refers to the layers of the PCB that the via connects, which is the primary factor determining its function and process complexity. | **Through-Hole** (drilled from top to bottom layer), **Blind Via** (connects a surface layer to an internal layer, e.g., 1-2), **Buried Via** (connects two or more internal layers, e.g., 3-4). |
| **钻孔尺寸** | 指在PCB上机械钻孔的实际直径。这是过孔的最小物理尺寸，决定了过孔的导通能力和制造成本。 | **小尺寸**（如74.93µm/3mil，用于高密度设计）、**标准尺寸**（如101.6µm/4mil）。单位通常为微米(µm)或毫英寸(mil)。 |
| **Drill Size** | The actual diameter of the mechanically drilled hole in the PCB. This is the minimum physical size of the via, determining its current-carrying capacity and manufacturing cost. | **Small size** (e.g., 74.93µm/3mil for HDI designs), **Standard size** (e.g., 101.6µm/4mil). Usually in microns (µm) or mils (mil). |
| **焊盘尺寸** | 指围绕在钻孔周围的铜环的直径。其主要功能是确保钻孔后孔壁与电路层可靠连接，尺寸必须大于钻孔尺寸。 | **统一焊盘**（如各层均为101.47µm）、**差异化焊盘**（如盲孔在特定层为219.96µm）、**大焊盘**（如203.2µm/8mil，用于电源或高可靠性连接）。单位通常为微米(µm)或毫英寸(mil)。 |
| **Pad Size** | The diameter of the copper ring surrounding the drill hole. Its primary function is to ensure a reliable connection between the plated hole wall and the circuit layer after drilling; the size must be larger than the drill size. | **Uniform Pad** (e.g., 101.47µm on all layers), **Differentiated Pad** (e.g., 219.96µm on specific layers for blind vias), **Large Pad** (e.g., 203.2µm/8mil for power or high-reliability connections). Usually in microns (µm) or mils (mil). |
注意：
**不要自己计算，直接从文档中获取，如果文档中没有直接的表述直接返回无**
输出应该遵循如下格式，比如:
drl1-2:74.93/219.96um, drl3-4:101.6/254um
比如:
op:101.47um, l2:101.47um, l3:101.47um, bot:101.47um
比如:
无

**问题：**
{query}