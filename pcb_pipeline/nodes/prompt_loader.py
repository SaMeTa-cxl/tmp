from __future__ import annotations

from pathlib import Path

from ..core.context import ExecutionContext
from ..core.node import Node


class PromptLoaderNode(Node):
    """Load a prompt file and stash its contents in the payload."""

    def __init__(self, prompt_path: Path, output_key: str) -> None:
        super().__init__()
        self.prompt_path = Path(prompt_path)
        self.output_key = output_key
        if not self.prompt_path.exists():
            raise FileNotFoundError(f"Prompt file not found: {self.prompt_path}")

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        """Load prompt file content and store it in the payload."""
        try:
            prompt_text = self.prompt_path.read_text(encoding="utf-8")
            return context.update(**{self.output_key: prompt_text})
        except FileNotFoundError:
            raise FileNotFoundError(
                f"Prompt file not found: {self.prompt_path}. "
                f"Ensure the file exists and the path is correct."
            )
        except Exception as e:
            raise RuntimeError(
                f"Failed to read prompt file '{self.prompt_path}': {e}"
            ) from e

