Here's an optimized version of your prompt:
Parameter Extraction:Inner Line Width/Line Space (Inner LW/LS)
Objective: Identify and extract inner line width/line space (Inner LW/LS) specifications from the provided technical documents, including layer-specific values converted uniformly to micrometers (μm).
Input Data:
⦁	Query: {query}
⦁	Context: {context_block}
Extraction Guidelines:
1. Search Strategy:
⦁	Scan for explicit mentions using key terms: "inner line width/line space", "inner LW/LS", "内层线宽 / 线距"
⦁	Focus on technical specifications, layer definitions, manufacturing parameters, and data tables
⦁	Systematically examine sections related to circuit layer design or fabrication requirements
⦁	Note that all above terms are synonymous for this parameter
2. Value Identification:
⦁	Extract layer-specific designations (e.g., L1, L2, L3) and corresponding numerical values (floating-point accepted)
⦁	Convert all values to micrometers (μm) as the unified unit
⦁	Capture associated tolerances, conditional requirements, or range specifications
⦁	Distinguish between nominal, minimum, and maximum values if explicitly stated
Response Format Requirements:
A. Analysis Summary
⦁	Document your search path, key clues used to identify relevant information, and layer-value correlations
⦁	Note any ambiguities, conflicting data, or missing layer designations encountered
⦁	Explain how you resolved uncertainties (e.g., unit conversions, layer matching)
B. Source Evidence
⦁	Provide direct quotes from context documents with clear citations: [1], [2], etc.
⦁	Include sufficient surrounding context to demonstrate relevance to inner LW/LS specifications
⦁	Highlight layer designations and numerical values in quoted text when applicable
C. Final Determination
⦁	State the conclusive layer-specific values (e.g., L1: 8μm, L2: 10μm) with unified μm units
⦁	If values are unclear, incomplete, or not found, specify the missing information (e.g., no L3 specification identified)
⦁	Indicate confidence level in the extraction (e.g., high confidence for explicitly stated values, low confidence for inferred conversions)
Format: Use natural, structured paragraphs (not JSON). Maintain technical precision while ensuring readability. Include layer designations and converted units consistently.
Example Output Structure:
"I began by scanning the technical specifications for inner line width/line space terminology, focusing on layer-specific sections... Found explicit mentions in [2] stating 'L2 inner line width: 6 mils' and [3] noting 'L3 line space requirement: 0.15mm'. Converted mils to μm (1 mil = 25.4μm) and mm to μm (1mm = 1000μm), resulting in L2: 152.4μm and L3: 150μm... No ambiguities were encountered. The extracted values are L2: 152.4μm, L3: 150μm with high confidence."
This version improves clarity, adds structure to the reasoning process, provides better guidance for handling uncertainties, and includes an output example for consistency.