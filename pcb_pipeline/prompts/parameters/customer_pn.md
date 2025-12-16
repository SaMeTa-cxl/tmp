## Parameter: Customer Part Number (Customer P/N)

Goal: Extract the customer part number information from the provided context.

Instructions:

Query: {query}

Context documents:
{context_block}

- Look for explicit mentions of customer part number in the context documents
- Check relevant sections, tables, or specifications
- Extract the specific value or requirement
- Note any units or tolerances if applicable

**Heuristic rules for identifying Customer P/N:**

1. **Primary candidate fields** (high probability):
   - `DWG.NO` or `DRAWING NO`: The content following these fields is very likely the Customer P/N
   - `Part no` (or `Part No`, `PART NO`): The content following this field can be the Customer P/N
   - **项目编码** (Project Code): The content following "项目编码" can be used as a reference for Customer P/N
   - **File name**: If the document explicitly mentions "文件名" (file name) or "File name" as a field, the content following this field can be used as a reference for Customer P/N. The file name (or document name) itself may also contain the Customer P/N
   - **Strings with REV suffix**: Any string immediately followed by a `REV` suffix (e.g., `XXXX REV.A`, `YYYY REV0`) is very likely the Customer P/N

2. **Priority rule** (when multiple candidates appear):
   - If both `DWG.NO` (or `DRAWING NO`) and `Part no` appear simultaneously, **prioritize `DWG.NO`/`DRAWING NO`** over `Part no`
   - Use the value from `DWG.NO`/`DRAWING NO` as the Customer P/N in such cases
   - If both "项目编码" (Project Code) and "文件名" (File name) appear simultaneously, **use the more detailed one** (the one with more information or longer content) as the Customer P/N

3. **Extraction guidance**:
   - Treat the above as primary candidates and extract them as the customer part number
   - Unless the context clearly indicates otherwise, these patterns strongly suggest Customer P/N

Your response should include:
1. **Reasoning Process**: Explain how you identified the information, what clues you found, and any ambiguities you encountered
2. **Source Citations**: Quote the exact text from the context documents with citations like [1], [2], etc.
3. **Extracted Value**: State the value you found, or indicate if it's unclear/not found

Do not format as JSON - provide clear, natural language reasoning with citations.
