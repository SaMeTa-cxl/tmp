"""
Metrics and monitoring utilities for PCB pipeline.

Provides execution time tracking, success/failure rate collection,
and performance metrics.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from collections import defaultdict

from .logging import get_logger

logger = get_logger(__name__)


@dataclass
class ExecutionMetrics:
    """Metrics for a single execution unit (node, component, or pipeline)."""

    name: str
    start_time: float
    end_time: Optional[float] = None
    success: bool = True
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def duration(self) -> float:
        """Calculate execution duration in seconds."""
        if self.end_time is None:
            return 0.0
        return self.end_time - self.start_time

    def finish(self, success: bool = True, error_message: Optional[str] = None) -> None:
        """Mark the execution as finished."""
        self.end_time = time.time()
        self.success = success
        self.error_message = error_message


class MetricsCollector:
    """
    Collects and aggregates execution metrics.
    
    Provides methods to track execution times, success rates, and other metrics.
    """

    def __init__(self) -> None:
        self.metrics: List[ExecutionMetrics] = []
        self._active_metrics: Dict[str, ExecutionMetrics] = {}

    def start(self, name: str, metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        Start tracking execution for a named operation.
        
        Args:
            name: Name of the operation
            metadata: Optional metadata to attach
            
        Returns:
            Metric ID for later reference
        """
        metric = ExecutionMetrics(
            name=name,
            start_time=time.time(),
            metadata=metadata or {},
        )
        metric_id = f"{name}_{len(self.metrics)}"
        self._active_metrics[metric_id] = metric
        return metric_id

    def finish(
        self,
        metric_id: str,
        success: bool = True,
        error_message: Optional[str] = None,
    ) -> None:
        """
        Finish tracking execution for a metric.
        
        Args:
            metric_id: ID returned from start()
            success: Whether the operation succeeded
            error_message: Error message if failed
        """
        if metric_id in self._active_metrics:
            metric = self._active_metrics.pop(metric_id)
            metric.finish(success=success, error_message=error_message)
            self.metrics.append(metric)
        else:
            logger.warning(f"Metric ID '{metric_id}' not found in active metrics")

    def get_summary(self) -> Dict[str, Any]:
        """
        Get summary statistics for all collected metrics.
        
        Returns:
            Dictionary with aggregated statistics
        """
        if not self.metrics:
            return {
                "total_executions": 0,
                "total_duration": 0.0,
                "success_rate": 0.0,
            }

        total_duration = sum(m.duration for m in self.metrics)
        successful = sum(1 for m in self.metrics if m.success)
        total = len(self.metrics)

        # Group by name
        by_name: Dict[str, List[ExecutionMetrics]] = defaultdict(list)
        for metric in self.metrics:
            by_name[metric.name].append(metric)

        summary: Dict[str, Any] = {
            "total_executions": total,
            "total_duration": total_duration,
            "average_duration": total_duration / total if total > 0 else 0.0,
            "success_rate": successful / total if total > 0 else 0.0,
            "successful_executions": successful,
            "failed_executions": total - successful,
            "by_operation": {},
        }

        # Per-operation statistics
        for name, metrics_list in by_name.items():
            op_duration = sum(m.duration for m in metrics_list)
            op_successful = sum(1 for m in metrics_list if m.success)
            summary["by_operation"][name] = {
                "count": len(metrics_list),
                "total_duration": op_duration,
                "average_duration": op_duration / len(metrics_list),
                "success_rate": op_successful / len(metrics_list),
                "successful": op_successful,
                "failed": len(metrics_list) - op_successful,
            }

        return summary

    def reset(self) -> None:
        """Clear all collected metrics."""
        self.metrics.clear()
        self._active_metrics.clear()


# Global metrics collector instance
_global_collector = MetricsCollector()


def get_metrics_collector() -> MetricsCollector:
    """Get the global metrics collector instance."""
    return _global_collector


def reset_metrics() -> None:
    """Reset the global metrics collector."""
    _global_collector.reset()

