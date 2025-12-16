"""
Script to update parameter registry with all 64 parameters.
"""

from pathlib import Path
import importlib.util

project_root = Path(__file__).resolve().parent.parent
params_dir = project_root / "pcb_pipeline" / "parameters"

# Get all parameter files
param_files = sorted([f.stem for f in params_dir.glob("*.py") if f.stem != "__init__" and f.stem != "base" and f.stem != "spec" and f.stem != "parameter_definitions"])

print(f"Found {len(param_files)} parameter files")

# Generate import statements and PARAMETER_SPECS tuple
imports = []
specs = []

for param_file in param_files:
    # Convert filename to variable name (e.g., order_type -> ORDER_TYPE_SPEC)
    var_name = param_file.upper().replace("-", "_") + "_SPEC"
    imports.append(f"from .{param_file} import {var_name}")
    specs.append(var_name)

# Generate __init__.py content
content = '''"""
Parameter registry for PCB extraction pipeline.

Each parameter defines its own prompt templates and component factory, allowing the
system to scale from a handful of fields to the full set of 64 parameters.
"""

from .spec import ParameterSpec
'''

# Add all imports
for imp in imports:
    content += f"{imp}\n"

content += "\nPARAMETER_SPECS: tuple[ParameterSpec, ...] = (\n"
for spec in specs:
    content += f"    {spec},\n"
content += ")\n\n"

content += "PARAMETER_MAP = {spec.parameter_id: spec for spec in PARAMETER_SPECS}\n\n"
content += '__all__ = ["ParameterSpec", "PARAMETER_SPECS", "PARAMETER_MAP"]\n'

# Write to file
init_file = params_dir / "__init__.py"
init_file.write_text(content, encoding="utf-8")
print(f"Updated {init_file}")
print(f"Total parameters: {len(specs)}")

