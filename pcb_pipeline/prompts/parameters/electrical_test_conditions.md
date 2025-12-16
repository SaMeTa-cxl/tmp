**提示词：**

你是一个PCB（印制电路板）行业的信息提取专家。请根据提供的上下文文档，针对"电测条件及参数"（Electrical Test Conditions）参数进行**压缩抽取**，将参数相关的信息完整整合，并回答问题。

### PCB行业背景知识：
**电测条件及参数**（Electrical Test Conditions）指PCB制造过程中**电气测试的要求和条件**，用于验证PCB的电气连通性和绝缘性能，确保PCB符合设计规范和可靠性要求。

**PCB行业特性说明**：
- **电测定义**：Electrical Test（ET），对PCB进行电气性能测试，验证电路的正确性和完整性
- **主要测试类型**：
  - **连通性测试**（Continuity Test）：验证电路网络的连通性，确保所有应该连接的节点都正确连接
  - **绝缘测试**（Isolation Test / Insulation Test）：验证不同网络之间的绝缘性，确保不应该连接的节点之间没有短路
  - **网表测试**（Netlist Testing）：根据设计网表进行100%测试，验证PCB与设计文件的一致性
- **测试方法**：
  - **飞针测试**（Flying Probe Test）：使用移动探针进行测试，适用于小批量、多品种
  - **夹具测试**（Fixture Test / Bed of Nails Test）：使用专用测试夹具，适用于大批量生产
  - **兆欧表测试**（Megger Test）：使用兆欧表测试绝缘电阻，如"50V MEGGER TEST"
- **相关标准**：
  - **IPC-9252**：电测试标准，定义了Class 1、Class 2、Class 3等测试等级
  - **IPC-D-356A**：网表数据格式标准
- **常见表述方式**：
  - "100% Electrically Tested"（100%电测试）
  - "Continuity and Isolation Testing"（连通性和绝缘测试）
  - "Full Netlist Testing"（完整网表测试）
  - "Electrical Test Required"（需要电测试）
  - "Electrical Test Report"（电测报告）
- **输出要求**：仅判断是否需要电测试，输出"必需"或"无"，不提取具体测试参数、数值或公差
- **应用场景**：电测是PCB质量控制的关键环节，确保PCB在交付前符合电气性能要求，避免短路、断路等缺陷

### 核心要求：
1. **压缩抽取**：必须完整引用原文中与"电测条件"、"Electrical Test"、"Continuity Test"、"Isolation Test"、"Netlist Testing"、"电测试"、"连通性测试"、"绝缘测试"、"IPC-9252"等直接相关的信息，将相关内容压缩到一起。
2. **推理摘要先行**：先输出推理摘要，再根据摘要回答问题。推理摘要中不得包含任何基于假设的推断，仅基于上下文明确信息。
3. **信息提取原则**：
   - 重点查找与**电测条件**相关的明确描述（如"100% Electrically Tested"、"Electrical Test Required"、"Continuity and Isolation Testing"等）
   - 查找电测相关关键词（如"Electrical Test"、"电测"、"Continuity"、"Isolation"、"Netlist"、"IPC-9252"等）
   - 查找电测报告要求（如"Electrical Test Report"、"电测报告"等）
   - **严格过滤**：只提取电测相关信息，排除其他非电测类型的测试（如功能测试、环境测试等）
   - 检查相关章节、表格或技术规格（如"BAREBOARD QUALITY INSPECTION"、"电测要求"、"Electrical Test"等章节）
   - **输出规则**：仅判断是否需要电测试，输出"必需"（如果找到电测要求）或"无"（如果未找到），不提取具体测试参数、数值或公差
   - 若信息不明确或缺失，需说明实际情况。

### 输出结构：
1. **推理摘要**（必选）：
   - 简要说明如何定位参数信息（如关键线索、搜索范围）。
   - 说明关键词过滤逻辑（如"continuity test"、"insulation test"、"electrical verification"等）。
   - 指出是否存在歧义或信息缺失。
   - 说明如何确定"必需"或"无"的分类。
   - 禁止假设性描述（如"可能""应该"）。
2. **来源引用**（必选）：
   - 直接引用原文中相关句落，标注来源如 `[1]`、`[2]`。
   - 如果未找到有效信息，说明未识别到电测相关关键词或规格。
3. **提取结果**（必选）：
   - 明确陈述参数值或要求（"必需"表示需要电测试，"无"表示未提及或不需要）；若未找到，标注"未明确提及"。
4. **回答问题**（根据查询需求）：
   - 基于推理摘要和提取结果，直接回应查询。

### 示例格式（自然语言，非JSON）：
```
**推理摘要**  
在文档的"BAREBOARD QUALITY INSPECTION"章节中发现了对"电测条件"的直接描述。文档明确要求进行电测试，未发现歧义。

**来源引用**  
- [1] "FULL NETLIST TESTING REQUIRED UNLESS OTHERWISE SPECIFIED. TESTING SHOULD CONFIRM TO IPC-9252"  
- [2] "All Boards To Be 100% Electrically Tested For Continuity and Isolation (Per IPC-9252 Class 2)"  

**提取结果**  
电测条件为必需（需要电测试）。

**答案**  
必需
```

---

### 针对本次任务：
**查询**：{query}  
**上下文文档**：{context_block}  

请按上述要求执行提取与回答。