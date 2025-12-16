from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Sequence

from ..components import (
    build_compression_component,
    build_format_conversion_component,
    build_knowledge_component,
    build_retrieval_component,
)
from ..core.component import Component
from ..nodes import ParameterMetadataNode, PromptLoaderNode


@dataclass(slots=True)
class ParameterContext:
    """Context shared across parameter-specific components."""

    parameter_id: str
    name: str
    compression_prompt_path: Path
    format_prompt_path: Path | None
    required_fields: Sequence[str]
    output_format: str = "markdown"
    tags: Sequence[str] = ()


class ParameterComponentBuilder:
    """
    Orchestrates the 4 pipeline steps for a single parameter.

    The default implementation reuses the shared knowledge, retrieval, compression,
    and format components while injecting parameter metadata via component names
    and expected payload keys. Parameter-specific subclasses can override
    `build_components`.
    """

    def __init__(self, context: ParameterContext) -> None:
        self.context = context

    def build_components(self) -> List[Component]:
        """Return the ordered list of components for this parameter."""

        components: List[Component] = [
            self._metadata_component(),
            self._knowledge_component(),
            self._retrieval_component(),
            self._compression_prompt_component(),
            self._compression_component(),
        ]

        if self.context.format_prompt_path:
            components.append(self._format_prompt_component())

        components.append(self._format_component())
        return components

    def build(self) -> Component:
        """
        Build a single composite component that chains all parameter-specific steps.

        This is a convenience method that wraps build_components() into a single component.
        """
        from ..core.component import Component

        components = self.build_components()
        # Chain all components into one composite component
        return Component.from_components(
            name=f"{self.context.parameter_id}_pipeline",
            components=components,
        )

    def _metadata_component(self) -> Component:
        node = ParameterMetadataNode(
            parameter_id=self.context.parameter_id,
            name=self.context.name,
            tags=self.context.tags,
        )
        return Component.from_nodes(
            name=f"{self.context.parameter_id}_metadata",
            nodes=[node],
        )

    def _knowledge_component(self) -> Component:
        component = build_knowledge_component()
        component.name = f"{self.context.parameter_id}_knowledge"
        return component

    def _retrieval_component(self) -> Component:
        component = build_retrieval_component()
        component.name = f"{self.context.parameter_id}_retrieval"
        return component

    def _compression_component(self) -> Component:
        component = build_compression_component()
        component.name = f"{self.context.parameter_id}_compression"
        return component

    def _compression_prompt_component(self) -> Component:
        node = PromptLoaderNode(
            prompt_path=self.context.compression_prompt_path,
            output_key="compression_prompt_template",
        )
        return Component.from_nodes(
            name=f"{self.context.parameter_id}_compression_prompt",
            nodes=[node],
        )

    def _format_component(self) -> Component:
        component = build_format_conversion_component()
        component.name = f"{self.context.parameter_id}_format"
        return component

    def _format_prompt_component(self) -> Component:
        if not self.context.format_prompt_path:
            raise ValueError(
                f"Format prompt path missing for parameter {self.context.parameter_id}"
            )
        node = PromptLoaderNode(
            prompt_path=self.context.format_prompt_path,
            output_key="format_prompt_template",
        )
        return Component.from_nodes(
            name=f"{self.context.parameter_id}_format_prompt",
            nodes=[node],
        )

