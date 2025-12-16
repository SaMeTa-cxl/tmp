"""
Task management utilities for asynchronous job processing.

Provides task status tracking and result storage for long-running operations.
"""

from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, Optional

from .logging import get_logger

logger = get_logger(__name__)


class TaskStatus(str, Enum):
    """Task execution status."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class TaskInfo:
    """Information about a task."""

    task_id: str
    status: TaskStatus
    created_at: float
    started_at: Optional[float] = None
    completed_at: Optional[float] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def duration(self) -> Optional[float]:
        """Calculate task duration in seconds."""
        if self.completed_at and self.started_at:
            return self.completed_at - self.started_at
        elif self.started_at:
            return time.time() - self.started_at
        return None

    @property
    def progress(self) -> float:
        """Get task progress as a percentage (0-100)."""
        if self.status == TaskStatus.COMPLETED:
            return 100.0
        elif self.status == TaskStatus.FAILED:
            return 0.0
        elif self.status == TaskStatus.RUNNING:
            # Calculate progress based on completed parameters
            if self.result and isinstance(self.result, dict):
                parameters = self.result.get("parameters", {})
                total_params = self.metadata.get("total_parameters", 0)
                if total_params > 0:
                    completed = len([p for p in parameters.values() if p.get("status") != "pending"])
                    return (completed / total_params) * 100.0
            return 50.0  # Fallback if we can't calculate
        return 0.0


class TaskManager:
    """
    Manages asynchronous task execution and status tracking.
    
    Provides in-memory storage for task information. For production use,
    consider using Redis or a database for persistence.
    """

    def __init__(self, max_tasks: int = 1000) -> None:
        """
        Initialize task manager.
        
        Args:
            max_tasks: Maximum number of tasks to keep in memory (older tasks are removed)
        """
        self.tasks: Dict[str, TaskInfo] = {}
        self.max_tasks = max_tasks

    def create_task(
        self,
        task_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Create a new task and return its ID.
        
        Args:
            task_id: Optional external task ID. If not provided, generates a new UUID.
            metadata: Optional metadata to attach to the task
            
        Returns:
            Task ID string
            
        Raises:
            ValueError: If task_id is provided and already exists with status PENDING or RUNNING.
                       Tasks with status COMPLETED or FAILED can be overwritten.
        """
        if task_id is None:
            task_id = str(uuid.uuid4())
        else:
            task_id = str(task_id)
            # Check if task already exists
            if task_id in self.tasks:
                existing_task = self.tasks[task_id]
                # If task is pending or running, reject the request
                if existing_task.status in (TaskStatus.PENDING, TaskStatus.RUNNING):
                    raise ValueError(
                        f"Task {task_id} already exists with status {existing_task.status.value}. "
                        f"Cannot create duplicate task while it is {existing_task.status.value}."
                    )
                # If task is completed or failed, allow overwriting (remove old task)
                elif existing_task.status in (TaskStatus.COMPLETED, TaskStatus.FAILED):
                    logger.info(
                        f"Task {task_id} already exists with status {existing_task.status.value}. "
                        f"Overwriting with new task."
                    )
                    # Remove the old task to allow creating a new one
                    del self.tasks[task_id]
                # For any other status (e.g., CANCELLED), also allow overwriting
                else:
                    logger.info(
                        f"Task {task_id} already exists with status {existing_task.status.value}. "
                        f"Overwriting with new task."
                    )
                    del self.tasks[task_id]
        
        task_info = TaskInfo(
            task_id=task_id,
            status=TaskStatus.PENDING,
            created_at=time.time(),
            metadata=metadata or {},
        )
        
        # Initialize result structure with task_name if available
        task_name = (metadata or {}).get("task_name", "")
        if task_name:
            task_info.result = {
                "task_name": task_name,
                "parameters": {},
                "executed_components": [],
                "parameters_processed": 0,
                "execution_time": 0.0,
                "metrics": {},
            }
        
        self.tasks[task_id] = task_info
        
        # Clean up old tasks if we exceed max_tasks
        if len(self.tasks) > self.max_tasks:
            self._cleanup_old_tasks()
        
        logger.debug(f"Created task {task_id}")
        return task_id

    def start_task(self, task_id: str) -> None:
        """Mark a task as started."""
        if task_id in self.tasks:
            self.tasks[task_id].status = TaskStatus.RUNNING
            self.tasks[task_id].started_at = time.time()
            logger.debug(f"Started task {task_id}")

    def complete_task(self, task_id: str, result: Dict[str, Any]) -> None:
        """
        Mark a task as completed with results.
        
        Args:
            task_id: Task ID
            result: Task result data
        """
        if task_id in self.tasks:
            self.tasks[task_id].status = TaskStatus.COMPLETED
            self.tasks[task_id].completed_at = time.time()
            self.tasks[task_id].result = result
            logger.debug(f"Completed task {task_id}")

    def fail_task(self, task_id: str, error: str) -> None:
        """
        Mark a task as failed.
        
        Args:
            task_id: Task ID
            error: Error message
        """
        if task_id in self.tasks:
            self.tasks[task_id].status = TaskStatus.FAILED
            self.tasks[task_id].completed_at = time.time()
            self.tasks[task_id].error = error
            logger.debug(f"Failed task {task_id}: {error}")

    def cancel_task(self, task_id: str) -> None:
        """Mark a task as cancelled."""
        if task_id in self.tasks:
            self.tasks[task_id].status = TaskStatus.CANCELLED
            self.tasks[task_id].completed_at = time.time()
            logger.debug(f"Cancelled task {task_id}")

    def get_task(self, task_id: str) -> Optional[TaskInfo]:
        """Get task information by ID."""
        return self.tasks.get(task_id)

    def update_task_metadata(self, task_id: str, metadata: Dict[str, Any]) -> None:
        """Update task metadata."""
        if task_id in self.tasks:
            self.tasks[task_id].metadata.update(metadata)

    def update_parameter_result(
        self,
        task_id: str,
        parameter_id: str,
        parameter_result: Dict[str, Any],
    ) -> None:
        """
        Incrementally update a single parameter result in the task.
        
        Args:
            task_id: Task ID
            parameter_id: Parameter ID
            parameter_result: Result for this parameter (should include 'status' field)
        """
        if task_id not in self.tasks:
            logger.warning(f"Task {task_id} not found, cannot update parameter result")
            return
        
        task_info = self.tasks[task_id]
        
        # Initialize result structure if needed
        if task_info.result is None:
            task_info.result = {
                "task_name": task_info.metadata.get("task_name", ""),
                "parameters": {},
                "executed_components": [],
                "parameters_processed": 0,
                "execution_time": 0.0,
                "metrics": {},
            }
        
        # Ensure parameters dict exists
        if "parameters" not in task_info.result:
            task_info.result["parameters"] = {}
        
        # Update the specific parameter result
        # Add status field to indicate completion
        parameter_result["status"] = "completed" if "error" not in parameter_result.get("metadata", {}) else "failed"
        task_info.result["parameters"][parameter_id] = parameter_result
        
        # Update parameters_processed count
        completed_count = len([
            p for p in task_info.result["parameters"].values()
            if p.get("status") in ("completed", "failed")
        ])
        task_info.result["parameters_processed"] = completed_count
        
        # Update progress in metadata
        total_params = task_info.metadata.get("total_parameters", 0)
        if total_params > 0:
            task_info.metadata["completed_parameters"] = completed_count
            task_info.metadata["progress_percentage"] = (completed_count / total_params) * 100.0
        
        logger.debug(
            f"Updated parameter {parameter_id} result for task {task_id} "
            f"({completed_count}/{total_params} completed)"
        )

    def _cleanup_old_tasks(self) -> None:
        """Remove old completed/failed tasks to free memory."""
        # Sort tasks by creation time and remove oldest completed/failed tasks
        sorted_tasks = sorted(
            self.tasks.items(),
            key=lambda x: x[1].created_at,
        )
        
        # Remove oldest completed/failed tasks
        removed = 0
        for task_id, task_info in sorted_tasks:
            if task_info.status in (TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED):
                del self.tasks[task_id]
                removed += 1
                if len(self.tasks) <= self.max_tasks:
                    break
        
        if removed > 0:
            logger.debug(f"Cleaned up {removed} old tasks")

    def list_tasks(
        self,
        status: Optional[TaskStatus] = None,
        limit: int = 100,
    ) -> list[TaskInfo]:
        """
        List tasks, optionally filtered by status.
        
        Args:
            status: Optional status filter
            limit: Maximum number of tasks to return
            
        Returns:
            List of task information
        """
        tasks = list(self.tasks.values())
        if status:
            tasks = [t for t in tasks if t.status == status]
        
        # Sort by creation time (newest first)
        tasks.sort(key=lambda x: x.created_at, reverse=True)
        return tasks[:limit]


# Global task manager instance
_global_task_manager = TaskManager()


def get_task_manager() -> TaskManager:
    """Get the global task manager instance."""
    return _global_task_manager

