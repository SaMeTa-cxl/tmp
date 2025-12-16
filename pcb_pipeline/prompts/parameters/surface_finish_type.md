## Parameter: Surface Finish Type

Goal: Extract the PCB surface finish type from the provided context.

Instructions:

Query: {query}

Context documents:
{context_block}

- Look for surface finish specifications (e.g., "ENIG", "HASL", "OSP", "Immersion Silver", "沉金", "无铅喷锡")
- Check finish specifications, process notes, or material lists
- Common finishes: ENIG (Electroless Nickel Immersion Gold), HASL (Hot Air Solder Leveling), OSP (Organic Solderability Preservative), Immersion Silver/Tin
- Note if it's lead-free or leaded HASL

Your response should include:
1. **Reasoning Process**: Explain how you identified the surface finish, what specifications you found, and any abbreviations you decoded
2. **Source Citations**: Quote the exact text from the context documents with citations like [1], [2], etc.
3. **Extracted Value**: State the surface finish type you found, or indicate if it's unclear/not found

Do not format as JSON - provide clear, natural language reasoning with citations.
