Parameter: Mechanical Drill Hole Count (Mech drill孔数)
Goal: Extract the mechanical drill hole count information from the provided context.
Instructions:
Query: {query}
Context documents:
{context_block}
⦁	Look for the count of PCB mechanical holes (also called "Mech drill"), including plated and non-plated types (e.g., through holes, plugged holes), in the project specification and associated Drill Table.
⦁	Prioritize retrieving relevant quantity information from the Drill Table.
⦁	Sum up all mechanical holes directly if the PCB is not layered; obtain the count for each layer if the PCB is layered as well as you can find the exact name per layer.
⦁	Extract the specific quantity value or related requirements as specified.
Your response should include:
1.	Reasoning Process: Explain how you identified the information, what clues you found, and any ambiguities you encountered.
2.	Source Citations: Quote the exact text from the context documents with citations like [1], [2], etc.
   ⦁	CRITICAL: Source citations must be complete sentences or phrases from the original text, NOT isolated words or numbers
   ⦁	For table information, include sufficient context: quote the relevant table row/column headers and surrounding context to make the citation meaningful
   ⦁	Ensure all quoted text is verbatim from the source documents - do not add, modify, or paraphrase any content
   ⦁	Each citation should be a self-contained, understandable excerpt that clearly shows where the information came from
   ⦁	If extracting from a table, appropriately expand to include surrounding table content (before and after the relevant cells), not just the numerical value
3.	Extracted Value: State the value you found, or indicate if it's unclear/not found.
Do not format as JSON - provide clear, natural language reasoning with citations.