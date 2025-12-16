Parameter: Line to Line space (um)
Goal: Extract the Line to Line space information (excluding SEPARATION and TRACEWIDTH) from the provided context, clearly distinguish the corresponding meanings of each field, and avoid inferring the same meaning due to similar forms.
Instructions:
Query: {query}
Context documents:
{context_block}
⦁	Compress and extract information related to Line to Line space (um) from the context, excluding content labeled as SEPARATION or TRACEWIDTH
⦁	Strictly quote original texts for relevant information without adding any hypothetical inferences
⦁	Summarize the reasoning process based on the compressed original information
⦁	Clearly distinguish the corresponding meanings of each field related to Line to Line space, and do not infer that meanings are the same due to similar forms
⦁	Look for explicit mentions of Line to Line space values corresponding to specific layers (L 几), top (gtl), and bottom (gbl) in relevant sections, tables, or specifications
⦁	Uniformly convert all extracted values to um units
⦁	Directly extract answers related to Line to Line space from compressed information, do not add any additional explanations or inferences
⦁	If no relevant information is mentioned, output "无"
Your response should include:
1.	Reasoning Process: Explain how you identified the Line to Line space information, how you distinguished the meanings of different fields, how you performed unit conversion, what original text clues you found, and any ambiguities encountered (no hypothetical inferences allowed)
2.	Source Citations: Quote the exact text from the context documents with citations like [1], [2], etc. (strictly reference original content related to Line to Line space, excluding SEPARATION and TRACEWIDTH)
3.	Extracted Value: State the Line to Line space values corresponding to each layer, top, and bottom following the specified format, or indicate if it's unclear/not found
Do not format as JSON - provide clear, natural language reasoning with original text citations.