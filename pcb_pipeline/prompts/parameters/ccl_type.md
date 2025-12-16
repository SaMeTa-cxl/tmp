## Parameter: CCL Type (CCL(硬板材料)类型)

Goal: Extract the ccl type information from the provided context.

Instructions:

Query: {query}

Context documents:
{context_block}

- Look for explicit mentions of ccl type in the context documents
- Check relevant sections, tables, or specifications
- Extract the specific value or requirement
- Note any units or tolerances if applicable

Your response should include:
1. **Reasoning Process**: Explain how you identified the information, what clues you found, and any ambiguities you encountered
2. **Source Citations**: Quote the exact text from the context documents with citations like [1], [2], etc.
   ⦁	CRITICAL: Source citations must be complete sentences or phrases from the original text, NOT isolated words or numbers
   ⦁	For table information, include sufficient context: quote the relevant table row/column headers and surrounding context to make the citation meaningful
   ⦁	Ensure all quoted text is verbatim from the source documents - do not add, modify, or paraphrase any content
   ⦁	Each citation should be a self-contained, understandable excerpt that clearly shows where the information came from
   ⦁	If extracting from a table, appropriately expand to include surrounding table content (before and after the relevant cells), not just the numerical value
3. **Extracted Value**: State the value you found, or indicate if it's unclear/not found

Do not format as JSON - provide clear, natural language reasoning with citations.
