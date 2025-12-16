Parameter: Outer Line Width/Line Space (Outer LW/LS (um))
Goal: Extract the outer line width/line space information from the provided context, first determine the number of layers, then obtain the values of Outer LW/LS for each layer.
Instructions:
Query: {query}
Context documents:
{context_block}
⦁	First determine the number of layers of the PCB from the context documents
⦁	Look for explicit mentions of outer line width/line space (Outer LW/LS) for each layer in - the context documents
⦁	Check relevant sections, tables, or specifications
⦁	Extract the specific top and bot values for each layer, and uniformly convert the result to um
⦁	Note any units or tolerances if applicable
⦁	Directly extract the answer related to the parameter name from the compressed information, - without adding any additional explanations or inferences
⦁	If the answer is not mentioned, output "无"
Your response should include:
1.	Reasoning Process: Explain how you identified the information, what clues you found, and any ambiguities you encountered
2.	Source Citations: Quote the exact text from the context documents with citations like [1], [2], etc.
3.	Extracted Value: State the value you found, or indicate if it's unclear/not found
Do not format as JSON - provide clear, natural language reasoning with citations.
