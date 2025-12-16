"""
Prompt Manager for parameter-specific prompts with version control.

Manages loading and versioning of compression and format prompts for PCB parameters.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass(frozen=True)
class PromptVersion:
    """Represents a versioned prompt file."""

    parameter_id: str
    prompt_type: str  # "compression" or "format"
    version: str
    path: Path

    @property
    def is_valid(self) -> bool:
        """Check if the prompt file exists."""
        return self.path.exists()


class PromptManager:
    """
    Manages parameter-specific prompts with version control.

    Prompt file naming convention:
    - Compression: `prompts/parameters/{parameter_id}.md` or `{parameter_id}_v{version}.md`
    - Format: `prompts/parameters/{parameter_id}_format.md` or `{parameter_id}_format_v{version}.md`

    Default version is "latest" which maps to files without version suffix.
    """

    def __init__(self, prompts_base_dir: Optional[Path] = None) -> None:
        """
        Initialize the prompt manager.

        Args:
            prompts_base_dir: Base directory for prompts. Defaults to `pcb_pipeline/prompts/parameters/`
        """
        if prompts_base_dir is None:
            prompts_base_dir = (
                Path(__file__).resolve().parent.parent.parent
                / "pcb_pipeline"
                / "prompts"
                / "parameters"
            )
        self.prompts_base_dir = Path(prompts_base_dir)
        if not self.prompts_base_dir.exists():
            self.prompts_base_dir.mkdir(parents=True, exist_ok=True)

    def get_compression_prompt(
        self, parameter_id: str, version: str = "latest"
    ) -> Optional[str]:
        """
        Load compression prompt for a parameter.

        Args:
            parameter_id: The parameter identifier (e.g., "layers", "board_thickness")
            version: Prompt version. "latest" uses the default file without version suffix.

        Returns:
            Prompt text if found, None otherwise.
        """
        prompt_path = self._resolve_prompt_path(parameter_id, "compression", version)
        if prompt_path and prompt_path.exists():
            return prompt_path.read_text(encoding="utf-8")
        return None

    def get_format_prompt(
        self, parameter_id: str, version: str = "latest"
    ) -> Optional[str]:
        """
        Load format prompt for a parameter.

        Args:
            parameter_id: The parameter identifier
            version: Prompt version. "latest" uses the default file without version suffix.

        Returns:
            Prompt text if found, None otherwise.
        """
        prompt_path = self._resolve_prompt_path(parameter_id, "format", version)
        if prompt_path and prompt_path.exists():
            return prompt_path.read_text(encoding="utf-8")
        return None

    def get_prompt_version(
        self, parameter_id: str, prompt_type: str, version: str = "latest"
    ) -> Optional[PromptVersion]:
        """
        Get a PromptVersion object for a specific prompt.

        Args:
            parameter_id: The parameter identifier
            prompt_type: "compression" or "format"
            version: Prompt version

        Returns:
            PromptVersion if found, None otherwise.
        """
        prompt_path = self._resolve_prompt_path(parameter_id, prompt_type, version)
        if prompt_path and prompt_path.exists():
            return PromptVersion(
                parameter_id=parameter_id,
                prompt_type=prompt_type,
                version=version,
                path=prompt_path,
            )
        return None

    def list_versions(self, parameter_id: str, prompt_type: str) -> list[str]:
        """
        List all available versions for a parameter's prompt.

        Args:
            parameter_id: The parameter identifier
            prompt_type: "compression" or "format"

        Returns:
            List of version strings (including "latest" if default file exists).
        """
        versions = []
        base_name = f"{parameter_id}" if prompt_type == "compression" else f"{parameter_id}_format"
        
        # Check for default (latest) version
        default_path = self.prompts_base_dir / f"{base_name}.md"
        if default_path.exists():
            versions.append("latest")

        # Check for versioned files
        pattern = f"{base_name}_v*.md"
        for path in self.prompts_base_dir.glob(pattern):
            # Extract version from filename: {base_name}_v{version}.md
            version_part = path.stem.replace(f"{base_name}_v", "")
            if version_part:
                versions.append(version_part)

        return sorted(versions)

    def _resolve_prompt_path(
        self, parameter_id: str, prompt_type: str, version: str
    ) -> Optional[Path]:
        """
        Resolve the file path for a prompt.

        Args:
            parameter_id: The parameter identifier
            prompt_type: "compression" or "format"
            version: Prompt version

        Returns:
            Path to the prompt file, or None if not found.
        """
        if prompt_type == "compression":
            base_name = parameter_id
        elif prompt_type == "format":
            base_name = f"{parameter_id}_format"
        else:
            raise ValueError(f"Invalid prompt_type: {prompt_type}")

        if version == "latest":
            # Default file without version suffix
            return self.prompts_base_dir / f"{base_name}.md"
        else:
            # Versioned file
            return self.prompts_base_dir / f"{base_name}_v{version}.md"


# Global prompt manager instance
_default_prompt_manager = PromptManager()


def get_prompt_manager() -> PromptManager:
    """Get the default prompt manager instance."""
    return _default_prompt_manager

