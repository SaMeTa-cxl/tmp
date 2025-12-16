Parameter Extraction: PAD to Line space (um)
Objective: Identify and extract outer copper thickness specifications from the provided technical documents.
Input Data:
⦁	Query: {query}
⦁	Context: {context_block}
Extraction Guidelines:
1. Search Strategy:
⦁	Scan for explicit mentions using key terms: "minimum PAD to Line space","焊盘到线路的最小间距","PAD to Line space"
⦁	Focus on technical specifications, material requirements, and manufacturing standards sections
⦁	Examine tables, datasheets, and parameter listings systematically
⦁	Note that all above terms are synonymous for this parameter
⦁	Pay attention to any description divided by layers (such as top,botttom,L2,etc.)
2. Value Identification:
⦁	Extract numerical values with their units (typically um) and corresponding layers
⦁	Capture any associated tolerances or conditional requirements
⦁	Distinguish between minimum, maximum, and nominal values when specified
Response Format Requirements:
A. Analysis Summary
⦁	Document your search path and key findings
⦁	Note any ambiguities or conflicting information encountered
⦁	Explain how you resolved uncertainties in interpretation
B. Source Evidence
⦁	Provide direct quotes with clear citations: [Doc 1], [Doc 2], etc.
⦁	Include sufficient context to demonstrate relevance
C. Final Determination
⦁	State the conclusive value with units
⦁	If unclear, specify what information is missing or contradictory
⦁	Indicate confidence level in the extraction
Format: Use natural, structured paragraphs (not JSON). Maintain technical precision while ensuring readability.
Example Output Structure:
"I began by scanning for PAD to Line space in the specifications section... Found relevant mention in [Doc 1] showing... The extracted values are L1:30um;L2:40um"