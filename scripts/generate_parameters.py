"""
Script to generate all 64 parameter definition files.

This script reads parameter definitions and generates:
1. Python parameter definition files
2. Compression prompt files
3. Format prompt files
"""

from __future__ import annotations

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from pcb_pipeline.parameters.parameter_definitions import PARAMETER_DEFINITIONS


def generate_parameter_file(parameter_id: str, chinese_name: str, english_name: str, description: str, tags: tuple[str, ...]) -> str:
    """Generate Python code for a parameter definition file."""
    
    # Convert parameter_id to Python variable name
    var_name = parameter_id.upper().replace("-", "_") + "_SPEC"
    
    # Generate file content
    content = f'''from __future__ import annotations

from pathlib import Path
from typing import List

from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

COMPRESSION_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent / "prompts" / "parameters" / "{parameter_id}.md"
)
FORMAT_PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "parameters"
    / "{parameter_id}_format.md"
)


def build_{parameter_id}_components() -> List[Component]:
    context = ParameterContext(
        parameter_id="{parameter_id}",
        name="{english_name}",
        compression_prompt_path=COMPRESSION_PROMPT_PATH,
        format_prompt_path=FORMAT_PROMPT_PATH,
        required_fields=("{parameter_id}",),
        output_format="markdown",
        tags={tags},
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()


{var_name} = ParameterSpec(
    parameter_id="{parameter_id}",
    name="{english_name}",
    description="{description}",
    compression_prompt_path=COMPRESSION_PROMPT_PATH,
    format_prompt_path=FORMAT_PROMPT_PATH,
    aliases=(),
    tags={tags},
    keywords=(),
    component_factory=build_{parameter_id}_components,
)
'''
    return content


def generate_compression_prompt(parameter_id: str, chinese_name: str, english_name: str) -> str:
    """Generate compression prompt template."""
    return f'''## Parameter: {english_name} ({chinese_name})

Goal: Extract the {english_name.lower()} information from the provided context.

Instructions:
- Look for explicit mentions of {english_name.lower()} in the context documents
- Check relevant sections, tables, or specifications
- Extract the specific value or requirement
- Note any units or tolerances if applicable

Your response should include:
1. **Reasoning Process**: Explain how you identified the information, what clues you found, and any ambiguities you encountered
2. **Source Citations**: Quote the exact text from the context documents with citations like [1], [2], etc.
3. **Extracted Value**: State the value you found, or indicate if it's unclear/not found

Do not format as JSON - provide clear, natural language reasoning with citations.
'''


def generate_format_prompt(parameter_id: str, chinese_name: str, english_name: str) -> str:
    """Generate format prompt template."""
    return f'''## Format: {english_name} ({chinese_name})

Format the extracted {english_name.lower()} information into a clear, structured output.

The input contains reasoning and extracted value for {english_name.lower()}.

Please format this information as a markdown table or structured text that clearly presents:
- The extracted value
- Any relevant units or specifications
- Source references if available

Keep the output concise and well-organized.
'''


def main():
    """Generate all parameter files."""
    params_dir = project_root / "pcb_pipeline" / "parameters"
    prompts_dir = project_root / "pcb_pipeline" / "prompts" / "parameters"
    
    # Ensure directories exist
    params_dir.mkdir(parents=True, exist_ok=True)
    prompts_dir.mkdir(parents=True, exist_ok=True)
    
    generated_files = []
    
    for param_id, (chinese_name, english_name, description, tags) in PARAMETER_DEFINITIONS.items():
        # Skip existing files (layers, board_thickness, surface_finish)
        if param_id in ("layers", "board_thickness", "surface_finish"):
            print(f"Skipping existing parameter: {param_id}")
            continue
        
        # Generate Python file
        param_file = params_dir / f"{param_id}.py"
        param_content = generate_parameter_file(param_id, chinese_name, english_name, description, tags)
        param_file.write_text(param_content, encoding="utf-8")
        generated_files.append(param_file)
        print(f"Generated: {param_file}")
        
        # Generate compression prompt
        compression_prompt = prompts_dir / f"{param_id}.md"
        compression_content = generate_compression_prompt(param_id, chinese_name, english_name)
        compression_prompt.write_text(compression_content, encoding="utf-8")
        generated_files.append(compression_prompt)
        print(f"Generated: {compression_prompt}")
        
        # Generate format prompt
        format_prompt = prompts_dir / f"{param_id}_format.md"
        format_content = generate_format_prompt(param_id, chinese_name, english_name)
        format_prompt.write_text(format_content, encoding="utf-8")
        generated_files.append(format_prompt)
        print(f"Generated: {format_prompt}")
    
    print(f"\nGenerated {len(generated_files)} files for {len(PARAMETER_DEFINITIONS) - 3} new parameters")
    print("Note: layers, board_thickness, and surface_finish were skipped as they already exist")


if __name__ == "__main__":
    main()

