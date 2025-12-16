from __future__ import annotations

import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Sequence

from ..core.component import Component


@dataclass(slots=True)
class ParameterSpec:
    """Metadata + factories describing how to extract one PCB parameter."""

    parameter_id: str
    name: str
    description: str
    compression_prompt_path: Path
    format_prompt_path: Path | None = None
    aliases: Sequence[str] = field(default_factory=tuple)
    tags: Sequence[str] = field(default_factory=tuple)
    keywords: Sequence[str] = field(default_factory=tuple)
    predefined_query: Sequence[str] | None = None  # List of pre-built queries for this parameter
    component_factory: Callable[[], List[Component]] | None = None

    def ensure_prompt_exists(self) -> None:
        if not self.compression_prompt_path.exists():
            raise FileNotFoundError(
                f"Compression prompt for parameter '{self.parameter_id}' not found at "
                f"{self.compression_prompt_path}"
            )
        if self.format_prompt_path and not self.format_prompt_path.exists():
            raise FileNotFoundError(
                f"Format prompt for parameter '{self.parameter_id}' not found at "
                f"{self.format_prompt_path}"
            )

    def build_components(self) -> List[Component]:
        if not self.component_factory:
            raise ValueError(
                f"Parameter '{self.parameter_id}' does not define component_factory."
            )
        return self.component_factory()

    def build_query(self, base_query: str = "") -> str:
        """
        Build a parameter-specific query from a base query and parameter metadata.

        If predefined_query list is set, a random query will be selected from the list
        (optionally combined with base_query). Otherwise, builds a query from parameter
        name, aliases, and keywords.

        Args:
            base_query: Base query string (may be empty)

        Returns:
            Query string - either a randomly selected predefined_query (if set) or
            augmented query from metadata
        """
        # If predefined query list exists, randomly select one (optionally combine with base_query)
        if self.predefined_query:
            # Randomly select one query from the list
            selected_query = random.choice(self.predefined_query)
            if base_query:
                # Combine predefined query with base query
                return f"{selected_query} {base_query}".strip()
            return selected_query

        # Otherwise, build query from metadata
        parts = [base_query] if base_query else []
        parts.append(f"PCB parameter: {self.name}")
        if self.aliases:
            parts.append(f"Also known as: {', '.join(self.aliases[:3])}")
        if self.keywords:
            # Add keywords to enhance retrieval
            parts.extend(self.keywords)
        return " ".join(parts).strip()

