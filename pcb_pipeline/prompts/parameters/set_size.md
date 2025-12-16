Parameter: Set Size (set size (mm))
Goal: xtract the set size information (also referred to as Estimated dimensions, panel size (set size), 拼板长宽尺寸) from the provided context. This includes values obtained from image dimensions, part structure size information in pictures, and other relevant sources.
Instructions:
Query: {query}
Context documents:
Context: {context_block}
Spec:{spec}

⦁	Compress and extract all information related to set size (including Estimated dimensions, panel size (set size), 拼板长宽尺寸) from the context
⦁	Strictly quote original texts for relevant information without adding any hypothetical inferences
⦁	Summarize the reasoning process based on the compressed original information
⦁	Priority sources for extraction: Image dimensions, part structure size information in pictures
⦁	Processing rules:
1.	If the length and width are separated into two values, calculate the sum of the two values first
2.	If the unit is mil, uniformly convert it to mm (1 mil = 0.0254 mm)
3.	Directly extract the answer related to set size from the compressed information, do not add any additional explanations or inferences
4.	If no relevant information is mentioned, output "无"
⦁	Look for explicit mentions of set size in relevant sections, tables, specifications, or image-related descriptions
Your response should include:
1.	Reasoning Process: Explain how you identified the information, what clues you found, and any ambiguities you encountered
2.	Source Citations: Quote the exact text from the context documents with citations like [1], [2], etc.
3.	Extracted Value: State the value you found, or indicate if it's unclear/not found
Do not format as JSON - provide clear, natural language reasoning with citations.