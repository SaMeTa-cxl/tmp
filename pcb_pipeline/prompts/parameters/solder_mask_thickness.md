Parameter Extraction: Solder Mask Thickness
Objective:  Identify and extract solder mask thickness specifications from the provided technical documents, with all values uniformly converted to micrometers (μm).
Input Data:
⦁	Query: {query}
⦁	Context: {context_block}
Extraction Guidelines:
1. Search Strategy:
⦁	Scan for explicit mentions using key terms: "solder mask thickness", "绿油厚度", "SM thickness", "solder resist thickness"
⦁	Focus on technical specifications, material requirements, surface finish sections, and datasheet tables
⦁	Systematically examine manufacturing standards or quality control parameter listings
⦁	Note that all above terms are synonymous for this parameter
2. Value Identification:
⦁	Extract numerical values with their original units, then convert all results uniformly to micrometers (μm)
⦁	Capture any associated tolerances, minimum/maximum limits, or nominal values
⦁	Distinguish between different regions (e.g., on pads, on traces) if specified
Response Format Requirements:
A. Analysis Summary
⦁	Document your search path and key clues used to locate solder mask thickness information
⦁	Note any ambiguities, conflicting values, or unit conversion considerations encountered
⦁	Explain how you resolved uncertainties (e.g., unit conversion methodology, interpretation of regional differences)
B. Source Evidence
⦁	Provide direct quotes from context documents with clear citations: [1], [2], etc.
⦁	Include sufficient surrounding context to demonstrate relevance to solder mask thickness specifications
C. Final Determination
-State the conclusive value(s) with units converted uniformly to micrometers (μm)
⦁	If values are unclear, incomplete, or not found, specify the missing information
⦁	Indicate confidence level in the extraction (e.g., high confidence for explicitly stated values, medium confidence for converted values)
Format: Use natural, structured paragraphs (not JSON). Maintain technical precision while ensuring readability. Ensure all final values are presented in μm.
Example Output Structure:
"I began by scanning the material specifications section for solder mask terminology, identifying key terms like ' 绿油厚度 ' and'solder mask thickness'... Found explicit mention in [1] stating 'Solder mask thickness on traces: 0.8 mil' and [2] noting 'Minimum solder mask thickness on pads: 0.05mm'. Converted mils to μm (1 mil = 25.4μm) and mm to μm (1mm = 1000μm), resulting in 20.32μm (traces) and 50μm (pads)... No ambiguities in conversion were encountered. The extracted values are 20.32μm (traces) and 50μm (pads) with high confidence."
This version improves clarity, adds structure to the reasoning process, provides better guidance for handling uncertainties, and includes an output example for consistency.