from __future__ import annotations
import re
from typing import List

from langchain.schema import Document

from ..core.context import ExecutionContext
from ..core.node import Node


class MarkdownLoader(Node):
    """
    Convert incoming markdown text into LangChain Document objects.
    
    Supports both single file and multiple files:
    - If markdown_text contains "# File: {filename}" separators, splits into multiple Documents
    - Each file becomes a separate Document with its filename in metadata
    - If no file separators found, treats entire text as a single Document
    """

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        markdown_text = context.payload.get("markdown_text")
        if not markdown_text:
            raise ValueError("`markdown_text` is required for knowledge ingestion.")

        # Check if markdown_text contains file separators (multiple files)
        # Pattern: "# File: {filename}" followed by content
        file_pattern = r"^# File: (.+?)\n\n(.*?)(?=^# File: |\Z)"
        matches = re.finditer(file_pattern, markdown_text, re.MULTILINE | re.DOTALL)
        
        documents: List[Document] = []
        base_metadata = context.metadata.copy()
        
        # If file separators found, split into multiple Documents
        file_matches = list(matches)
        if file_matches:
            for match in file_matches:
                file_name = match.group(1).strip()
                file_content = match.group(2).strip()
                
                # Create metadata with file information
                file_metadata = base_metadata.copy()
                file_metadata["source_file"] = file_name
                file_metadata["file_index"] = len(documents)
                
                documents.append(
                    Document(page_content=file_content, metadata=file_metadata)
                )
        else:
            # No file separators found, treat as single Document
            documents = [Document(page_content=markdown_text, metadata=base_metadata)]
        
        return context.update(documents=documents)

