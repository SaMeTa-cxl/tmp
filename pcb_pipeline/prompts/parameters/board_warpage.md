Parameter: Board Warpage (板翘曲)
Goal: Extract the board warpage information from the provided context.
Instructions:
Query: {query}
Context documents:
{context_block}
Extraction Guidelines:
1. Search Strategy:
⦁	Scan for explicit mentions using key terms: "board warpage", "warp and twist", "maximum allowable warp", "板翘曲"
⦁	Focus on dimensional specifications, quality requirements, and manufacturing standards sections
⦁	Examine tables, datasheets, and tolerance specifications systematically
⦁	Note that all above terms relate to the same warpage parameter
2. Value Identification:
⦁	Extract numerical values with their units (typically inches or percentage/%)
⦁	Capture maximum allowable limits and associated tolerances
⦁	Distinguish between warp and twist specifications when both are present
⦁	Note any conditional requirements based on board size or thickness
⦁	IMPORTANT: When citing values, always include the complete context from the source - never cite just a number or word without surrounding text
⦁	For table data, ensure citations include table structure (headers, row labels) to provide full context
Response Format Requirements:
1.	Reasoning Process: Explain how you identified the information, what clues you found, and any ambiguities you encountered
2.	Source Citations: Quote the exact text from the context documents with citations like [1], [2], etc.
   ⦁	CRITICAL: Source citations must be complete sentences or phrases from the original text, NOT isolated words or numbers
   ⦁	For table information, include sufficient context: quote the relevant table row/column headers and surrounding context to make the citation meaningful
   ⦁	Ensure all quoted text is verbatim from the source documents - do not add, modify, or paraphrase any content
   ⦁	Each citation should be a self-contained, understandable excerpt that clearly shows where the information came from
   ⦁	If extracting from a table, appropriately expand to include surrounding table content (before and after the relevant cells), not just the numerical value
3.	Extracted Value: State the value you found, or indicate if it's unclear/not found
Format: Use natural, structured paragraphs (not JSON). Maintain technical precision while ensuring readability.
Do not format as JSON - provide clear, natural language reasoning with citations.