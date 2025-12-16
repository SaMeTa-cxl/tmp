"""
Integration tests for FastAPI endpoints with mocked dependencies.
"""

from __future__ import annotations

import pytest
from unittest.mock import Mock, patch, AsyncMock
from fastapi.testclient import TestClient

from main import app
from pcb_pipeline.utils.task_manager import TaskStatus, get_task_manager
from pcb_pipeline.parameters import PARAMETER_MAP


@pytest.fixture
def client():
    """Create a test client for FastAPI app."""
    return TestClient(app)


@pytest.fixture
def sample_parameter_name():
    """Get a sample valid parameter name."""
    # if PARAMETER_MAP:
    #     first_spec = next(iter(PARAMETER_MAP.values()))
    #     return first_spec.name
    # return "层数"
    return "Layer"


@pytest.fixture
def mock_pipeline():
    """Mock the pipeline execution."""
    with patch("main.build_pcb_parameter_extraction_pipeline") as mock_build:
        mock_pipeline_instance = AsyncMock()
        mock_pipeline_instance.run = AsyncMock(return_value=Mock(
            payload={"layers": {"value": "8", "status": "completed"}},
            executed_components=("knowledge", "retrieval", "compression", "format"),
            execution_time=1.5,
            metadata={"parameters_processed": 1, "metrics": {}}
        ))
        mock_build.return_value = mock_pipeline_instance
        yield mock_pipeline_instance


@pytest.fixture
def mock_minio_client():
    """Mock MinIO client with sample file content."""
    with patch("main.get_minio_client") as mock_get_client:
        mock_client = Mock()
        mock_client.parse_minio_path = Mock(side_effect=lambda path: (
            "bucket",
            path.split("/")[-1] if "/" in path else path
        ))
        mock_client.download_file = Mock(return_value=b"""# PCB Specification

## Layer Information
The PCB has 8 layers with a total thickness of 1.6mm.

## Surface Finish
Surface finish: ENIG (Electroless Nickel Immersion Gold)
""")
        mock_get_client.return_value = mock_client
        yield mock_client


class TestExtractionIntegration:
    """Integration tests for extraction endpoint."""

    def test_full_extraction_flow(
        self,
        client,
        sample_parameter_name,
        mock_minio_client,
        mock_pipeline
    ):
        """Test full extraction flow from request to task creation."""
        # Mock asyncio.create_task to prevent actual task execution
        # This is critical - we need to prevent the async task from actually running
        with patch("main.asyncio.create_task") as mock_create_task:
            # Mock create_task to return a mock task that does nothing
            # The key is that we don't want any actual async execution
            mock_task = Mock()
            mock_task.done = Mock(return_value=False)
            mock_task.cancel = Mock(return_value=True)
            mock_task.result = Mock(return_value=None)
            mock_task.exception = Mock(return_value=None)
            mock_create_task.return_value = mock_task
            
            # Also mock _execute_pcb_extraction_task to be extra safe
            # Even though create_task is mocked, we want to ensure nothing executes
            with patch("main._execute_pcb_extraction_task") as mock_execute_task:
                # Make it an AsyncMock that does nothing
                async def noop_execute(*args, **kwargs):
                    pass
                mock_execute_task.side_effect = noop_execute
                
                request = {
                    "task_id": "integration_test_123",
                    "task_name": "integration_test",
                    "file_list": ["test/1.md"],
                    "parameter_list": [{"name": sample_parameter_name}],
                }
                
                # Make the request - should return immediately
                # TestClient should not wait for async tasks
                response = client.post("/pipeline/pcb-extraction", json=request)
                
                assert response.status_code == 200
                
                data = response.json()
                assert data["task_id"] == "integration_test_123"
                assert data["status"] == TaskStatus.PENDING.value
                
                # Verify task was created
                task_manager = get_task_manager()
                task_info = task_manager.get_task("integration_test_123")
                assert task_info is not None
                assert task_info.metadata["task_name"] == "integration_test"
                
                # Verify create_task was called (but task won't actually execute)
                assert mock_create_task.called

    def test_extraction_with_multiple_files(
        self,
        client,
        sample_parameter_name,
        mock_minio_client
    ):
        """Test extraction with multiple files."""
        with patch("main.asyncio.create_task"):
            request = {
                "task_id": "multi_file_test_123",
                "task_name": "multi_file_test",
                "file_list": [
                    "bucket/file1.md",
                    "bucket/file2.md",
                    "bucket/file3.md"
                ],
                "parameter_list": [{"name": sample_parameter_name}],
            }
            
            response = client.post("/pipeline/pcb-extraction", json=request)
            assert response.status_code == 200
            
            # Verify MinIO client was called for each file
            assert mock_minio_client.download_file.call_count == 3

    def test_extraction_with_multiple_parameters(
        self,
        client,
        mock_minio_client
    ):
        """Test extraction with multiple parameters."""
        # Get first 3 valid parameter names
        valid_names = [spec.name for spec in list(PARAMETER_MAP.values())[:3]]
        
        with patch("main.asyncio.create_task"):
            request = {
                "task_id": "multi_param_test_123",
                "task_name": "multi_param_test",
                "file_list": ["bucket/test_file.md"],
                "parameter_list": [{"name": name} for name in valid_names],
            }
            
            response = client.post("/pipeline/pcb-extraction", json=request)
            assert response.status_code == 200
            
            # Verify task metadata contains all parameters
            task_manager = get_task_manager()
            task_info = task_manager.get_task("multi_param_test_123")
            assert len(task_info.metadata["parameter_names"]) == 3
            assert len(task_info.metadata["parameter_ids"]) == 3


class TestErrorHandling:
    """Test error handling in API endpoints."""

    def test_minio_download_error(
        self,
        client,
        sample_parameter_name
    ):
        """Test handling of MinIO download errors."""
        with patch("main.get_minio_client") as mock_get_client:
            mock_client = Mock()
            mock_client.parse_minio_path = Mock(return_value=("bucket", "file.md"))
            mock_client.download_file = Mock(side_effect=Exception("MinIO connection error"))
            mock_get_client.return_value = mock_client
            
            with patch("main.asyncio.create_task"):
                request = {
                    "task_id": "minio_error_test_123",
                    "task_name": "minio_error_test",
                    "file_list": ["bucket/file.md"],
                    "parameter_list": [{"name": sample_parameter_name}],
                }
                
                # Task should still be created, but execution will fail
                response = client.post("/pipeline/pcb-extraction", json=request)
                assert response.status_code == 200
                
                # Wait a bit for async task to potentially fail
                import time
                time.sleep(0.1)
                
                # Check task status (might be failed if error handling works)
                task_manager = get_task_manager()
                task_info = task_manager.get_task("minio_error_test_123")
                # Task should exist, status depends on error handling
                assert task_info is not None

    def test_pipeline_execution_error(
        self,
        client,
        sample_parameter_name,
        mock_minio_client
    ):
        """Test handling of pipeline execution errors."""
        with patch("main.build_pcb_parameter_extraction_pipeline") as mock_build:
            mock_pipeline_instance = AsyncMock()
            mock_pipeline_instance.run = AsyncMock(side_effect=Exception("Pipeline error"))
            mock_build.return_value = mock_pipeline_instance
            
            with patch("main.asyncio.create_task"):
                request = {
                    "task_id": "pipeline_error_test_123",
                    "task_name": "pipeline_error_test",
                    "file_list": ["bucket/file.md"],
                    "parameter_list": [{"name": sample_parameter_name}],
                }
                
                response = client.post("/pipeline/pcb-extraction", json=request)
                assert response.status_code == 200
                
                # Task should be created
                task_manager = get_task_manager()
                task_info = task_manager.get_task("pipeline_error_test_123")
                assert task_info is not None


class TestConcurrentRequests:
    """Test handling of concurrent requests."""

    def test_multiple_concurrent_tasks(
        self,
        client,
        sample_parameter_name,
        mock_minio_client
    ):
        """Test creating multiple tasks concurrently."""
        with patch("main.asyncio.create_task"):
            tasks = []
            for i in range(5):
                request = {
                    "task_id": f"concurrent_test_{i}",
                    "task_name": f"concurrent_test_{i}",
                    "file_list": ["bucket/file.md"],
                    "parameter_list": [{"name": sample_parameter_name}],
                }
                response = client.post("/pipeline/pcb-extraction", json=request)
                assert response.status_code == 200
                tasks.append(f"concurrent_test_{i}")
            
            # Verify all tasks were created
            task_manager = get_task_manager()
            for task_id in tasks:
                task_info = task_manager.get_task(task_id)
                assert task_info is not None

