"""
Script to add predefined_query lists to all parameter files.

This script reads each parameter file and adds a predefined_query list
with 2-3 relevant queries based on the parameter's name and description.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from pcb_pipeline.parameters.parameter_definitions import PARAMETER_DEFINITIONS

PARAM_DIR = project_root / "pcb_pipeline" / "parameters"


def generate_queries(parameter_id: str, chinese_name: str, english_name: str, description: str) -> list[str]:
    """Generate relevant queries for a parameter based on its metadata."""
    queries = []
    
    # Generate queries based on parameter type and name
    if "order" in parameter_id:
        queries.append(f"What is the {english_name.lower()}?")
        queries.append(f"Find information about {english_name.lower()}")
        queries.append(f"{chinese_name}是什么？")
    elif "layer" in parameter_id or "layers" in parameter_id:
        queries.append(f"What is the total number of layers in the PCB stack-up?")
        queries.append(f"How many layers does the PCB have?")
        queries.append(f"What is the layer count of the PCB?")
    elif "thickness" in parameter_id:
        queries.append(f"What is the {english_name.lower()}?")
        queries.append(f"Find the {english_name.lower()} specification")
        queries.append(f"{chinese_name}是多少？")
    elif "size" in parameter_id or "dimension" in parameter_id:
        queries.append(f"What is the {english_name.lower()}?")
        queries.append(f"Find the {english_name.lower()} specification")
        queries.append(f"{chinese_name}的尺寸是多少？")
    elif "space" in parameter_id or "spacing" in parameter_id:
        queries.append(f"What is the {english_name.lower()}?")
        queries.append(f"Find the {english_name.lower()} requirement")
        queries.append(f"{chinese_name}是多少？")
    elif "hole" in parameter_id or "via" in parameter_id or "drill" in parameter_id:
        queries.append(f"What is the {english_name.lower()}?")
        queries.append(f"Find the {english_name.lower()} specification")
        queries.append(f"{chinese_name}的要求是什么？")
    elif "copper" in parameter_id:
        queries.append(f"What is the {english_name.lower()}?")
        queries.append(f"Find the {english_name.lower()} specification")
        queries.append(f"{chinese_name}是多少？")
    elif "finish" in parameter_id or "surface" in parameter_id:
        queries.append(f"What is the {english_name.lower()}?")
        queries.append(f"Find the {english_name.lower()} requirement")
        queries.append(f"{chinese_name}是什么？")
    elif "material" in parameter_id or "type" in parameter_id:
        queries.append(f"What is the {english_name.lower()}?")
        queries.append(f"Find the {english_name.lower()} specification")
        queries.append(f"{chinese_name}是什么？")
    elif "test" in parameter_id or "testing" in parameter_id:
        queries.append(f"What are the {english_name.lower()}?")
        queries.append(f"Find the {english_name.lower()} requirements")
        queries.append(f"{chinese_name}是什么？")
    elif "standard" in parameter_id or "requirement" in parameter_id:
        queries.append(f"What is the {english_name.lower()}?")
        queries.append(f"Find the {english_name.lower()} specification")
        queries.append(f"{chinese_name}是什么？")
    elif "tolerance" in parameter_id or "alignment" in parameter_id:
        queries.append(f"What is the {english_name.lower()}?")
        queries.append(f"Find the {english_name.lower()} requirement")
        queries.append(f"{chinese_name}是多少？")
    elif "quantity" in parameter_id or "count" in parameter_id:
        queries.append(f"What is the {english_name.lower()}?")
        queries.append(f"Find the {english_name.lower()}")
        queries.append(f"{chinese_name}是多少？")
    else:
        # Generic queries for other parameters
        queries.append(f"What is the {english_name.lower()}?")
        queries.append(f"Find information about {english_name.lower()}")
        queries.append(f"{chinese_name}是什么？")
    
    return queries


def update_parameter_file(param_id: str, queries_str: str) -> bool:
    """Update a parameter file to add predefined_query list."""
    file_path = PARAM_DIR / f"{param_id}.py"
    if not file_path.exists():
        print(f"File not found: {param_id}.py")
        return False
    
    content = file_path.read_text(encoding="utf-8")
    original_content = content
    
    # Check if predefined_query already exists as a list
    if re.search(r'predefined_query\s*=\s*\[', content):
        print(f"Skipping {param_id}: already has predefined_query list")
        return False
    
    # Remove commented predefined_query if exists
    content = re.sub(r'#\s*predefined_query\s*=\s*"[^"]*".*?\n', '', content)
    
    # Remove single string predefined_query if exists
    content = re.sub(r'predefined_query\s*=\s*"[^"]*",?\s*\n', '', content)
    
    # Find component_factory line and add predefined_query before it
    lines = content.split('\n')
    new_lines = []
    added = False
    
    for i, line in enumerate(lines):
        # Check if this is the component_factory line
        if 'component_factory=' in line and not added:
            # Get indentation from this line
            indent = len(line) - len(line.lstrip())
            # Add predefined_query before component_factory
            new_lines.append(' ' * indent + f'predefined_query={queries_str},')
            added = True
        new_lines.append(line)
    
    if added:
        content = '\n'.join(new_lines)
        if content != original_content:
            file_path.write_text(content, encoding="utf-8")
            print(f"Updated {param_id}.py")
            return True
    
    print(f"No changes needed for {param_id}.py")
    return False


def main():
    updated_count = 0
    skipped_count = 0
    
    for param_id, (chinese_name, english_name, description, tags) in PARAMETER_DEFINITIONS.items():
        queries = generate_queries(param_id, chinese_name, english_name, description)
        # Format queries as Python list string with proper indentation
        query_lines = [f'"{q}"' for q in queries]
        queries_str = "[\n        " + ",\n        ".join(query_lines) + ",\n    ]"
        
        if update_parameter_file(param_id, queries_str):
            updated_count += 1
        else:
            skipped_count += 1
    
    print(f"\nUpdated {updated_count} parameter files")
    print(f"Skipped {skipped_count} parameter files")
    print(f"Total: {len(PARAMETER_DEFINITIONS)} parameters")


if __name__ == "__main__":
    main()

