"""
Pytest configuration and shared fixtures.
"""

from __future__ import annotations

import pytest
from pathlib import Path
from tempfile import TemporaryDirectory

from pcb_pipeline.core.context import ExecutionContext
from pcb_pipeline.utils.logging import setup_logging
from pcb_pipeline.utils.task_manager import get_task_manager


@pytest.fixture(scope="session")
def setup_test_logging():
    """Setup logging for tests."""
    setup_logging(level="DEBUG")


@pytest.fixture
def temp_dir():
    """Provide a temporary directory for tests."""
    with TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def sample_context():
    """Provide a sample execution context."""
    return ExecutionContext(
        metadata={"test": True},
        payload={"query": "test query", "test_data": "sample"},
    )


@pytest.fixture
def sample_markdown():
    """Provide sample markdown text for testing."""
    return """# PCB Specification

## Layer Information
The PCB has 8 layers with a total thickness of 1.6mm.

## Surface Finish
Surface finish: ENIG (Electroless Nickel Immersion Gold)

## Board Thickness
Standard board thickness: 1.6mm ± 0.1mm
"""


@pytest.fixture(autouse=True)
def cleanup_tasks():
    """Clean up tasks after each test."""
    yield
    # Clean up all tasks after each test
    task_manager = get_task_manager()
    # Get all task IDs and remove them
    task_ids = list(task_manager.tasks.keys())
    for task_id in task_ids:
        if task_id in task_manager.tasks:
            del task_manager.tasks[task_id]

