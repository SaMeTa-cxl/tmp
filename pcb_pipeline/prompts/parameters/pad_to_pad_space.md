Parameter Extraction: PAD to PAD Space
Objective: Extract pad to pad space information (measured in micrometers/um) from the provided context documents.
Input Data:
⦁	Query: {query}
⦁	Context: {context_block}
Extraction Guidelines:
1. Search Strategy:
⦁	Scan for explicit mentions using the key term: "pad to pad space"
⦁	Focus on relevant technical sections, specification tables, and parameter listings
⦁	Examine datasheets, design requirements, and manufacturing standards systematically
⦁	Prioritize sections that detail component spacing or dimensional requirements
2. Value Identification:
⦁	Extract numerical values with their associated unit (micrometers/um)
⦁	Capture any specified tolerances, minimum/maximum limits, or nominal requirements
⦁	Note conditional constraints or special cases if applicable to the pad to pad space
Response Format Requirements:
A. Analysis Summary
⦁	Document the search process and key clues that led to identifying the information
⦁	Note any ambiguities, missing details, or conflicting data encountered
⦁	Explain how uncertainties in interpretation were addressed (if applicable)
B. Source Evidence
⦁	Provide direct quotes from the context documents with clear citations: [Doc 1], [Doc 2], etc.
⦁	Include enough surrounding context to validate the relevance of the quoted text
C. Final Determination
⦁	State the extracted pad to pad space value with its unit (um)
⦁	If the value is unclear or not found, specify the gap in available information
⦁	Indicate confidence level in the extracted value or determination
Format: Use natural, structured paragraphs (not JSON). Maintain technical accuracy while ensuring readability.
Example Output Structure:
"I started by searching for the term 'pad to pad space' in the context documents, focusing on specification tables and dimensional requirement sections... Relevant information was found in [Doc 2], which states... The extracted pad to pad space value is 100um, with no additional tolerances specified..."