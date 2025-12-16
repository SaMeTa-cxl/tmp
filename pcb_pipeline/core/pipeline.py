from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Iterable, List, Sequence

from ..utils.logging import get_logger
from ..utils.metrics import get_metrics_collector
from .component import Component
from .context import ExecutionContext
from .exceptions import ComponentExecutionError

logger = get_logger(__name__)


@dataclass(slots=True)
class PipelineResult:
    """
    Result of pipeline execution.
    
    Attributes:
        payload: Final payload data from the pipeline (same as ExecutionContext.payload)
        metadata: Execution metadata (timestamps, counts, etc.)
        executed_components: List of component names that were executed
        errors: List of error messages (if any occurred)
        execution_time: Total execution time in seconds
    """

    payload: dict
    metadata: dict
    executed_components: Sequence[str] = field(default_factory=tuple)
    errors: Sequence[str] = field(default_factory=tuple)
    execution_time: float = 0.0


@dataclass(slots=True)
class Pipeline:
    """
    Pipeline orchestrates components according to the defined flow.
    
    Provides error handling, logging, and performance tracking for component execution.
    Components are executed sequentially, and failures are propagated.
    """

    name: str
    components: List[Component]

    @classmethod
    def from_components(cls, name: str, components: Iterable[Component]) -> "Pipeline":
        """
        Create a pipeline from an iterable of components.
        
        Args:
            name: Name of the pipeline
            components: Iterable of Component instances
            
        Returns:
            Configured Pipeline instance
        """
        return cls(name=name, components=list(components))

    async def run(self, context: ExecutionContext) -> PipelineResult:
        """
        Execute all components in the pipeline sequentially.
        
        Args:
            context: Execution context with initial payload and metadata.
            
        Returns:
            PipelineResult with payload, metadata, and execution information.
            
        Raises:
            ComponentExecutionError: If a component fails and cannot continue.
        """
        start_time = time.time()
        metrics = get_metrics_collector()
        metric_id = metrics.start(
            name=f"pipeline:{self.name}",
            metadata={"component_count": len(self.components)},
        )
        
        logger.info(f"Starting pipeline: {self.name}")
        executed = []
        errors = []
        
        try:
            for component in self.components:
                try:
                    logger.debug(f"Executing component: {component.name}")
                    context = await component.execute(context)
                    executed.append(component.name)
                except Exception as e:
                    error_msg = f"Component '{component.name}' failed: {e}"
                    logger.error(error_msg, exc_info=True)
                    errors.append(error_msg)
                    raise ComponentExecutionError(
                        component_name=component.name,
                        message=str(e),
                        original_error=e,
                    ) from e
            
            execution_time = time.time() - start_time
            metrics.finish(metric_id, success=True)
            
            logger.info(
                f"Pipeline {self.name} completed. "
                f"Executed {len(executed)} components in {execution_time:.2f}s."
            )
        except Exception as e:
            execution_time = time.time() - start_time
            metrics.finish(metric_id, success=False, error_message=str(e))
            raise
        
        # Extract payload and metadata for clarity and consistency
        payload = context.payload
        metadata = context.metadata
        
        return PipelineResult(
            payload=payload,
            metadata=metadata,
            executed_components=tuple(executed),
            errors=tuple(errors),
            execution_time=execution_time,
        )
