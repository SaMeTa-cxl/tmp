from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Iterable, List

from ..utils.logging import get_logger
from ..utils.metrics import get_metrics_collector
from .context import ExecutionContext
from .exceptions import NodeExecutionError
from .node import Node

logger = get_logger(__name__)


@dataclass(slots=True)
class Component:
    """
    Logical grouping of nodes that achieves a business capability.
    
    Provides error handling, logging, and performance tracking for node execution.
    """

    name: str
    nodes: List[Node]

    @classmethod
    def from_nodes(cls, name: str, nodes: Iterable[Node]) -> "Component":
        """
        Create a component from an iterable of nodes.
        
        Args:
            name: Name of the component
            nodes: Iterable of Node instances
            
        Returns:
            Configured Component instance
        """
        return cls(name=name, nodes=list(nodes))

    @classmethod
    def from_components(cls, name: str, components: Iterable["Component"]) -> "Component":
        """
        Create a composite component from an iterable of components.
        
        This flattens all nodes from the given components into a single component.
        Useful for creating higher-level abstractions.
        
        Args:
            name: Name of the composite component
            components: Iterable of Component instances to flatten
            
        Returns:
            Composite Component with all nodes from sub-components
        """
        all_nodes: List[Node] = []
        for component in components:
            all_nodes.extend(component.nodes)
        return cls(name=name, nodes=all_nodes)

    async def execute(self, context: ExecutionContext) -> ExecutionContext:
        """
        Execute all nodes in the component sequentially.
        
        Args:
            context: Execution context to process.
            
        Returns:
            Updated execution context.
            
        Raises:
            NodeExecutionError: If a node fails and cannot continue.
        """
        start_time = time.time()
        metrics = get_metrics_collector()
        metric_id = metrics.start(
            name=f"component:{self.name}",
            metadata={"node_count": len(self.nodes)},
        )
        
        logger.debug(f"Executing component: {self.name} with {len(self.nodes)} nodes")
        
        try:
            for node in self.nodes:
                node_start = time.time()
                node_metric_id = metrics.start(
                    name=f"node:{node.name}",
                    metadata={"component": self.name},
                )
                
                try:
                    logger.debug(f"Running node: {node.name}")
                    context = await node.run(context)
                    node_duration = time.time() - node_start
                    metrics.finish(node_metric_id, success=True)
                    logger.debug(f"Node {node.name} completed in {node_duration:.3f}s")
                except Exception as e:
                    node_duration = time.time() - node_start
                    error_msg = f"Node '{node.name}' in component '{self.name}' failed: {e}"
                    logger.error(error_msg, exc_info=True)
                    metrics.finish(node_metric_id, success=False, error_message=str(e))
                    raise NodeExecutionError(
                        node_name=node.name,
                        message=str(e),
                        original_error=e,
                    ) from e
            
            component_duration = time.time() - start_time
            metrics.finish(metric_id, success=True)
            logger.debug(f"Component {self.name} completed in {component_duration:.3f}s")
        except Exception as e:
            component_duration = time.time() - start_time
            metrics.finish(metric_id, success=False, error_message=str(e))
            raise
        
        return context
