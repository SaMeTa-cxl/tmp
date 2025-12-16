from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from .context import ExecutionContext


class Node(ABC):
    """Smallest execution unit in the PCB pipeline."""

    def __init__(self, name: str | None = None) -> None:
        self.name = name or self.__class__.__name__

    async def __call__(self, context: ExecutionContext) -> ExecutionContext:
        return await self.run(context)

    @abstractmethod
    async def run(self, context: ExecutionContext) -> ExecutionContext:
        """Perform the node's work and return the updated context."""

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name={self.name!r})"

