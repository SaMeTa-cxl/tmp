"""
Simple script to add predefined_query lists to all parameter files.
Avoids importing pcb_pipeline modules to prevent dependency issues.
"""

import re
from pathlib import Path

# Paths
project_root = Path(__file__).resolve().parent.parent
param_dir = project_root / "pcb_pipeline" / "parameters"
definitions_file = param_dir / "parameter_definitions.py"


def extract_parameter_definitions():
    """Extract parameter definitions from parameter_definitions.py without importing."""
    content = definitions_file.read_text(encoding="utf-8")
    
    # Parse the PARAMETER_DEFINITIONS dictionary
    params = {}
    pattern = r'"(\w+)":\s*\("([^"]+)",\s*"([^"]+)",\s*"([^"]+)",\s*\([^)]+\)\)'
    
    for match in re.finditer(pattern, content):
        param_id = match.group(1)
        chinese_name = match.group(2)
        english_name = match.group(3)
        description = match.group(4)
        params[param_id] = (chinese_name, english_name, description)
    
    return params


def generate_queries(param_id: str, chinese_name: str, english_name: str) -> list[str]:
    """Generate relevant queries for a parameter."""
    queries = []
    
    # Generate 3 queries: English question, English alternative, Chinese question
    queries.append(f"What is the {english_name.lower()}?")
    queries.append(f"Find information about {english_name.lower()}")
    queries.append(f"{chinese_name}是什么？")
    
    return queries


def update_parameter_file(param_id: str, queries: list[str]) -> bool:
    """Update a parameter file to add predefined_query list."""
    file_path = param_dir / f"{param_id}.py"
    if not file_path.exists():
        return False
    
    content = file_path.read_text(encoding="utf-8")
    original_content = content
    
    # Check if predefined_query already exists as a list
    if re.search(r'predefined_query\s*=\s*\[', content):
        return False
    
    # Remove commented predefined_query if exists
    content = re.sub(r'#\s*predefined_query\s*=\s*"[^"]*".*?\n', '', content)
    
    # Remove single string predefined_query if exists
    content = re.sub(r'predefined_query\s*=\s*"[^"]*",?\s*\n', '', content)
    
    # Find component_factory line and add predefined_query before it
    lines = content.split('\n')
    new_lines = []
    added = False
    
    for line in lines:
        if 'component_factory=' in line and not added:
            indent = len(line) - len(line.lstrip())
            # Format queries as Python list
            query_lines = [f'"{q}"' for q in queries]
            queries_str = "[\n" + " " * (indent + 4) + ",\n".join([f"{' ' * (indent + 4)}{q}" for q in query_lines]) + ",\n" + " " * indent + "]"
            new_lines.append(' ' * indent + f'predefined_query={queries_str},')
            added = True
        new_lines.append(line)
    
    if added:
        content = '\n'.join(new_lines)
        if content != original_content:
            file_path.write_text(content, encoding="utf-8")
            return True
    
    return False


def main():
    params = extract_parameter_definitions()
    updated = 0
    skipped = 0
    
    for param_id, (chinese_name, english_name, description) in params.items():
        queries = generate_queries(param_id, chinese_name, english_name)
        if update_parameter_file(param_id, queries):
            print(f"Updated {param_id}.py")
            updated += 1
        else:
            skipped += 1
    
    print(f"\nUpdated {updated} files")
    print(f"Skipped {skipped} files (already have predefined_query or file not found)")
    print(f"Total: {len(params)} parameters")


if __name__ == "__main__":
    main()

