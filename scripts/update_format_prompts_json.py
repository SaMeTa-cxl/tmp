"""
Script to update all format prompt templates to require JSON format with 答案 and 原文出处 fields.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

PROMPTS_DIR = project_root / "pcb_pipeline" / "prompts" / "parameters"

JSON_FORMAT_REQUIREMENT = """
请将结果格式化为 JSON 格式，必须包含以下两个字段：
- "答案": 提取的参数值（字符串）
- "原文出处": 包含原文引用的数组（字符串数组）

输出示例：
{
  "答案": "提取的参数值",
  "原文出处": ["原文引用1", "原文引用2"]
}

请确保输出是有效的 JSON 格式，不要包含任何额外的文本或说明。
"""


def update_format_prompt(file_path: Path) -> bool:
    """Update a format prompt file to require JSON format with 答案 and 原文出处."""
    try:
        content = file_path.read_text(encoding="utf-8")
        
        # Check if JSON requirement already exists (count occurrences)
        json_requirement_count = content.count('"答案"')
        has_old_instructions = any(keyword in content.lower() for keyword in [
            "markdown table", "structured text", "| item | value |",
            "keep the table", "keep the output", "format this information as"
        ])
        
        # If already has JSON requirement and no old instructions, skip
        if json_requirement_count > 0 and not has_old_instructions:
            print(f"  Skipping {file_path.name} - already has JSON requirement")
            return False
        
        lines = content.split("\n")
        new_lines = []
        skip_old_instructions = False
        found_json_requirement = False
        in_json_requirement = False
        
        for i, line in enumerate(lines):
            # Detect if we're in a JSON requirement block
            if '"答案"' in line or '"原文出处"' in line or "请将结果格式化为 JSON" in line:
                in_json_requirement = True
                if not found_json_requirement:
                    found_json_requirement = True
                # Skip duplicate JSON requirements
                if json_requirement_count > 1 and in_json_requirement:
                    # Check if this is a duplicate (after first occurrence)
                    continue
            
            # Stop JSON requirement block when we hit empty line or new section
            if in_json_requirement and (line.strip() == "" or line.startswith("#") or line.startswith("Input")):
                in_json_requirement = False
            
            # Skip old format instructions (markdown table, structured text, etc.)
            if any(keyword in line.lower() for keyword in [
                "markdown table", "structured text", "| item | value |",
                "keep the table", "keep the output", "format this information as"
            ]):
                skip_old_instructions = True
                continue
            
            # Stop skipping when we hit a new section or empty line after instructions
            if skip_old_instructions:
                if line.strip() == "" or line.startswith("#") or line.startswith("Input"):
                    skip_old_instructions = False
                else:
                    continue
            
            # Skip if in duplicate JSON requirement block
            if in_json_requirement and found_json_requirement and json_requirement_count > 1:
                continue
            
            new_lines.append(line)
            
            # Insert JSON requirement after "Output format: {format}" if not found
            if not found_json_requirement and ("Output format:" in line or "{format}" in line):
                new_lines.append("")
                new_lines.extend(JSON_FORMAT_REQUIREMENT.strip().split("\n"))
                found_json_requirement = True
        
        # If JSON requirement not found, add it at the end
        if not found_json_requirement:
            new_lines.append("")
            new_lines.extend(JSON_FORMAT_REQUIREMENT.strip().split("\n"))
        
        updated_content = "\n".join(new_lines)
        # Clean up multiple empty lines
        updated_content = "\n".join([line for i, line in enumerate(updated_content.split("\n")) 
                                     if i == 0 or line.strip() != "" or updated_content.split("\n")[i-1].strip() != ""])
        file_path.write_text(updated_content, encoding="utf-8")
        print(f"  Updated {file_path.name}")
        return True
    except Exception as e:
        print(f"  Error updating {file_path.name}: {e}")
        return False


def main():
    """Update all format prompt templates."""
    if not PROMPTS_DIR.exists():
        print(f"Error: Prompts directory not found: {PROMPTS_DIR}")
        return
    
    format_files = sorted([f for f in PROMPTS_DIR.glob("*_format.md")])
    
    print(f"Found {len(format_files)} format prompt files")
    print()
    
    updated_count = 0
    
    print("Updating format prompts...")
    for file_path in format_files:
        if update_format_prompt(file_path):
            updated_count += 1
    
    print()
    print(f"Summary:")
    print(f"  Updated {updated_count} format prompt files")
    print(f"  Total: {len(format_files)} files processed")


if __name__ == "__main__":
    main()

