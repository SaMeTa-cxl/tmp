"""
Script to update all prompt templates with placeholders.

This script adds {query} and {context_block} placeholders to compression prompts,
and {reasoning_text} and {format} placeholders to format prompts.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

PROMPTS_DIR = project_root / "pcb_pipeline" / "prompts" / "parameters"


def update_compression_prompt(file_path: Path) -> bool:
    """Update a compression prompt file to include {query} and {context_block} placeholders."""
    try:
        content = file_path.read_text(encoding="utf-8")
        
        # Check if placeholders already exist
        if "{query}" in content and "{context_block}" in content:
            print(f"  Skipping {file_path.name} - already has placeholders")
            return False
        
        # Find where to insert the placeholders
        # Look for "Instructions:" section or similar patterns
        lines = content.split("\n")
        new_lines = []
        inserted = False
        
        for i, line in enumerate(lines):
            new_lines.append(line)
            
            # Insert query and context_block after Instructions section or before "Your response should include"
            if not inserted:
                if "Your response should include" in line or "Instructions:" in line:
                    # Insert after the current line or after a few lines
                    if i + 1 < len(lines) and lines[i + 1].strip() == "":
                        # Next line is empty, insert after it
                        continue
                    elif i + 1 < len(lines):
                        # Insert after current line
                        new_lines.append("")
                        new_lines.append("Query: {query}")
                        new_lines.append("")
                        new_lines.append("Context documents:")
                        new_lines.append("{context_block}")
                        new_lines.append("")
                        inserted = True
                elif i == len(lines) - 1 and not inserted:
                    # Reached end, insert before last line
                    new_lines.insert(-1, "")
                    new_lines.insert(-1, "Query: {query}")
                    new_lines.insert(-1, "")
                    new_lines.insert(-1, "Context documents:")
                    new_lines.insert(-1, "{context_block}")
                    inserted = True
        
        if not inserted:
            # Append at the end
            new_lines.append("")
            new_lines.append("Query: {query}")
            new_lines.append("")
            new_lines.append("Context documents:")
            new_lines.append("{context_block}")
        
        updated_content = "\n".join(new_lines)
        file_path.write_text(updated_content, encoding="utf-8")
        print(f"  Updated {file_path.name}")
        return True
    except Exception as e:
        print(f"  Error updating {file_path.name}: {e}")
        return False


def update_format_prompt(file_path: Path) -> bool:
    """Update a format prompt file to include {reasoning_text} and {format} placeholders."""
    try:
        content = file_path.read_text(encoding="utf-8")
        
        # Check if placeholders already exist
        if "{reasoning_text}" in content or "{format_input_text}" in content:
            print(f"  Skipping {file_path.name} - already has placeholders")
            return False
        
        # Find where to insert the placeholders
        lines = content.split("\n")
        new_lines = []
        inserted_reasoning = False
        inserted_format = False
        
        for i, line in enumerate(lines):
            # Replace "Output format: ..." with placeholder
            if "Output format:" in line and not inserted_format:
                new_lines.append("Output format: {format}")
                inserted_format = True
                continue
            
            new_lines.append(line)
            
            # Insert reasoning_text placeholder
            if not inserted_reasoning:
                if "Input:" in line or "The input contains" in line or "reasoning" in line.lower():
                    # Insert after the current line
                    if i + 1 < len(lines) and lines[i + 1].strip() == "":
                        continue
                    else:
                        new_lines.append("")
                        new_lines.append("Input (reasoning from compression stage):")
                        new_lines.append("{reasoning_text}")
                        inserted_reasoning = True
        
        # If format placeholder not found, add it
        if not inserted_format:
            # Try to find where to insert it
            for i, line in enumerate(new_lines):
                if "format" in line.lower() and "output" in line.lower() and not inserted_format:
                    # Replace this line
                    new_lines[i] = "Output format: {format}"
                    inserted_format = True
                    break
        
        # If still not inserted, append at appropriate location
        if not inserted_reasoning:
            # Find a good place to insert (after "Input:" or "The input contains")
            for i, line in enumerate(new_lines):
                if "Input:" in line or "The input contains" in line:
                    new_lines.insert(i + 1, "")
                    new_lines.insert(i + 2, "Input (reasoning from compression stage):")
                    new_lines.insert(i + 3, "{reasoning_text}")
                    inserted_reasoning = True
                    break
        
        # If still not inserted, append at the end
        if not inserted_reasoning:
            new_lines.append("")
            new_lines.append("Input (reasoning from compression stage):")
            new_lines.append("{reasoning_text}")
        
        if not inserted_format:
            new_lines.append("")
            new_lines.append("Format the output as {format}.")
        
        updated_content = "\n".join(new_lines)
        file_path.write_text(updated_content, encoding="utf-8")
        print(f"  Updated {file_path.name}")
        return True
    except Exception as e:
        print(f"  Error updating {file_path.name}: {e}")
        return False


def main():
    """Update all prompt templates."""
    if not PROMPTS_DIR.exists():
        print(f"Error: Prompts directory not found: {PROMPTS_DIR}")
        return
    
    compression_files = sorted([f for f in PROMPTS_DIR.glob("*.md") if not f.name.endswith("_format.md")])
    format_files = sorted([f for f in PROMPTS_DIR.glob("*_format.md")])
    
    print(f"Found {len(compression_files)} compression prompt files")
    print(f"Found {len(format_files)} format prompt files")
    print()
    
    updated_compression = 0
    updated_format = 0
    
    print("Updating compression prompts...")
    for file_path in compression_files:
        if update_compression_prompt(file_path):
            updated_compression += 1
    
    print()
    print("Updating format prompts...")
    for file_path in format_files:
        if update_format_prompt(file_path):
            updated_format += 1
    
    print()
    print(f"Summary:")
    print(f"  Updated {updated_compression} compression prompt files")
    print(f"  Updated {updated_format} format prompt files")
    print(f"  Total: {updated_compression + updated_format} files updated")


if __name__ == "__main__":
    main()

