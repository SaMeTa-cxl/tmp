from __future__ import annotations

from typing import Dict, Sequence

from ..core.context import ExecutionContext
from ..core.node import Node


class ParameterMetadataNode(Node):
    """Inject parameter-specific metadata into the execution context payload."""

    def __init__(
        self,
        parameter_id: str,
        name: str,
        tags: Sequence[str] | None = None,
    ) -> None:
        super().__init__()
        self.parameter_id = parameter_id
        self.name = name
        self.tags = list(tags or [])

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        """Inject parameter metadata into the execution context."""
        return context.update(
            parameter_id=self.parameter_id,
            parameter_name=self.name,
            parameter_tags=self.tags,
        )

