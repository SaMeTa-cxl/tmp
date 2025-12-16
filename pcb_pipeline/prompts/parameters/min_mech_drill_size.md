Parameter: min. Mech drill size (mm)最小机械孔
Goal: Extract the 'min. Mech drill size (mm)最小机械孔' from the provided context.
Instructions:
Query: {query}
Context documents:
{context_block}
⦁	Confirm the minimum allowable/achievable mechanical drill size (in mm) for the PCB as specified in the technical specification.
⦁	Recognizing mechanical drills (also called "mech drill", including through holes, plugged holes, plated holes, etc.) and ignoring non-mechanical drills like mouse bites or laser vias.
⦁	Search all relevant sections, context documents, pictures, tables, especially drill tables (if available) for explicit mentions of minimum mechanical drill size.
⦁	Prioritize keywords such as "MIN HOLE SIZE" or "minimum"; compare drill graphics/legends if no such keywords are found.
⦁	Extract the specific minimum mechanical drill size value or requirement, and note any applicable units or tolerances.
Your response should include:
1.	Reasoning Process: Explain how you identified the information, what clues you found, and any ambiguities you encountered.
2.	Source Citations: Quote the exact text from the context documents with citations like [1], [2], etc.
3.	Extracted Value: State the value you found. Do not round the value or omit the unit (mm). Indicate if it's unclear/not found..
Do not format as JSON - provide clear, natural language reasoning with citations.