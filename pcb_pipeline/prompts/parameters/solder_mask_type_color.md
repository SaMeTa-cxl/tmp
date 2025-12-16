Parameter Extraction: Solder Mask Type or Color (绿油类型或颜色要求)
Objective: Identify and extract solder mask (also referred to as solder resist or 绿油 / 防焊层) type or color requirements from provided technical documents, adhering to the specified output norms: "None", "Green", "Matte Black", "Black", "Blue", "Matte Green", "Red", "White".
Input Data:
⦁	Query: {query}
⦁	Context: {context_block}
Extraction Guidelines:
1. Search Strategy:
⦁	Look for explicit mentions of solder mask type/color (or equivalent terms: 绿油，防焊层，阻焊层) in the context documents
⦁	Check relevant sections, tables, or specification segments (e.g., material requirements, PCB surface finish specs)
⦁	Correlate "solder mask requirements" with 绿油类型 / 颜色要求 (anti-solder layer requirements) as defined
⦁	Reference the terminology classification for clarification:
⦁	Type/Characteristics: Solder mask process/performance types (photosensitive/thermosetting/environmentally friendly/high-temperature resistant)
⦁	Color Requirements: Solder mask appearance specs (Green/Matte Black/Black/Blue/Matte Green/Red/White)
⦁	Scenario Adaptation: PCB application scenarios (rigid/flexible/high-frequency/automotive electronics boards)
2. Value Identification:
⦁	Extract specific solder mask type/color requirements per document specifications
⦁	Adhere strictly to the output norm: only return "None", "Green", "Matte Black", "Black", "Blue", "Matte Green", "Red", or "White"
⦁	Note any associated conditions (e.g., scenario-specific requirements) if applicable, but prioritize the standardized output values
Response Format Requirements:
A. Analysis Summary
⦁	Document your search path (e.g., prioritized sections for material/finish specs) and keyword correlation logic (e.g., linking "防焊层" to solder mask)
⦁	Note any ambiguities (e.g., conflicting color mentions or non-standard terminology)
⦁	Explain how you aligned findings with the standardized output norms
B. Source Evidence
⦁	Provide direct quotes from the context documents with clear citations: [1], [2], etc.
⦁	Include sufficient surrounding context to demonstrate relevance to solder mask type/color requirements
⦁	If no valid information is found, state that no solder mask (绿油 / 防焊层) type/color specifications were identified
C. Final Determination
⦁	Explicitly state the result using the standardized output values: "None", "Green", "Matte Black", "Black", "Blue", "Matte Green", "Red", or "White"
⦁	Indicate confidence level in the extraction (e.g., "High confidence" for explicit color mentions, "Medium confidence" for inferred requirements)
Format: Use natural, structured paragraphs (not JSON). Maintain technical precision while ensuring readability; avoid non-standard terminology in the final result.
Example Output Structure:
"I began by scanning the context documents for solder mask-related terms (e.g., 'solder mask color', ' 绿油颜色 ', ' 防焊层要求 ') and focusing on PCB material specification sections. In [Doc 2], I found the quote: 'All rigid PCBs shall use green solder mask (photosensitive type) for surface insulation'—this explicitly mentions 'green' as the solder mask color, aligning with the standardized output norm. No ambiguities were encountered, as the color requirement is clear. Based on the explicit color mention, the final determination is Green. Confidence level is High."
This version improves clarity, adds structure to the reasoning process, provides better guidance for handling uncertainties, and includes an output example for consistency.