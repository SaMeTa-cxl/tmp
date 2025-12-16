"""
Tests for FastAPI endpoints.
"""

from __future__ import annotations

import json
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
    # Get the first parameter name from PARAMETER_MAP
    if PARAMETER_MAP:
        first_spec = next(iter(PARAMETER_MAP.values()))
        return first_spec.name
    return "层数"


@pytest.fixture
def sample_extraction_request(sample_parameter_name):
    """Create a sample PCB extraction request."""
    return {
        "task_id": "test_task_123",
        "task_name": "test_pcb_case",
        "file_list": ["bucket/file1.md", "bucket/file2.md"],
        "parameter_list": [{"name": sample_parameter_name}],
    }


@pytest.fixture
def mock_minio_client():
    """Mock MinIO client."""
    with patch("main.get_minio_client") as mock_get_client:
        mock_client = Mock()
        mock_client.parse_minio_path = Mock(return_value=("bucket", "file1.md"))
        mock_client.download_file = Mock(return_value=b"# Test File\n\nSample content")
        mock_get_client.return_value = mock_client
        yield mock_client


class TestRootEndpoint:
    """Test root endpoint."""

    def test_root(self, client):
        """Test root endpoint returns correct message."""
        response = client.get("/")
        assert response.status_code == 200
        assert response.json() == {"message": "Hello from FastAPI!"}


class TestHealthEndpoint:
    """Test health check endpoint."""

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "version" in data
        assert "checks" in data

    def test_health_check_without_metrics(self, client):
        """Test health check without metrics."""
        response = client.get("/health?include_metrics=false")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data


class TestMetricsEndpoint:
    """Test metrics endpoints."""

    def test_get_metrics(self, client):
        """Test getting metrics."""
        response = client.get("/metrics")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)

    def test_reset_metrics(self, client):
        """Test resetting metrics."""
        response = client.post("/metrics/reset")
        assert response.status_code == 200
        assert response.json() == {"message": "Metrics reset successfully"}


class TestTaskEndpoints:
    """Test task management endpoints."""

    def test_get_task_status_not_found(self, client):
        """Test getting status of non-existent task."""
        response = client.get("/tasks/non_existent_task")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_get_task_result_not_found(self, client):
        """Test getting result of non-existent task."""
        response = client.get("/tasks/non_existent_task/result")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_get_task_result_failed_task(self, client):
        """Test getting result of failed task."""
        task_manager = get_task_manager()
        task_id = "failed_task_123"
        
        # Create and fail a task
        task_manager.create_task(
            task_id=task_id,
            metadata={"task_name": "failed_test"}
        )
        task_manager.fail_task(task_id, "Test error message")
        
        response = client.get(f"/tasks/{task_id}/result")
        assert response.status_code == 500
        assert "failed" in response.json()["detail"].lower()

    def test_get_task_status_success(self, client):
        """Test getting status of existing task."""
        task_manager = get_task_manager()
        task_id = "status_test_123"
        
        task_manager.create_task(
            task_id=task_id,
            metadata={"task_name": "status_test"}
        )
        
        response = client.get(f"/tasks/{task_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["task_id"] == task_id
        assert data["status"] == TaskStatus.PENDING.value
        assert "progress" in data
        assert "created_at" in data

    def test_get_task_result_pending(self, client):
        """Test getting result of pending task (should return partial results)."""
        task_manager = get_task_manager()
        task_id = "pending_result_123"
        
        task_manager.create_task(
            task_id=task_id,
            metadata={"task_name": "pending_test"}
        )
        
        response = client.get(f"/tasks/{task_id}/result")
        assert response.status_code == 200
        data = response.json()
        assert data["task_name"] == "pending_test"
        assert isinstance(data["parameters"], dict)
        assert data["parameters_processed"] == 0


class TestExtractionEndpoint:
    """Test PCB extraction endpoint."""

    def test_extract_invalid_empty_file_list(self, client, sample_parameter_name):
        """Test extraction with empty file_list."""
        request = {
            "task_id": "test_123",
            "task_name": "test",
            "file_list": [],
            "parameter_list": [{"name": sample_parameter_name}],
        }
        response = client.post("/pipeline/pcb-extraction", json=request)
        assert response.status_code == 400
        assert "file_list" in response.json()["detail"].lower()

    def test_extract_invalid_empty_parameter_list(self, client):
        """Test extraction with empty parameter_list."""
        request = {
            "task_id": "test_123",
            "task_name": "test",
            "file_list": ["bucket/file1.md"],
            "parameter_list": [],
        }
        response = client.post("/pipeline/pcb-extraction", json=request)
        assert response.status_code == 400
        assert "parameter_list" in response.json()["detail"].lower()

    def test_extract_invalid_parameter_list_not_dict(self, client):
        """Test extraction with parameter_list containing non-dict elements."""
        request = {
            "task_id": "test_123",
            "task_name": "test",
            "file_list": ["bucket/file1.md"],
            "parameter_list": ["not_a_dict"],
        }
        response = client.post("/pipeline/pcb-extraction", json=request)
        assert response.status_code == 400
        assert "dictionary" in response.json()["detail"].lower()

    def test_extract_invalid_parameter_list_missing_name(self, client):
        """Test extraction with parameter_list missing 'name' key."""
        request = {
            "task_id": "test_123",
            "task_name": "test",
            "file_list": ["bucket/file1.md"],
            "parameter_list": [{"not_name": "value"}],
        }
        response = client.post("/pipeline/pcb-extraction", json=request)
        assert response.status_code == 400
        assert "name" in response.json()["detail"].lower()

    def test_extract_invalid_parameter_name(self, client):
        """Test extraction with invalid parameter name."""
        request = {
            "task_id": "test_123",
            "task_name": "test",
            "file_list": ["bucket/file1.md"],
            "parameter_list": [{"name": "InvalidParameterName"}],
        }
        response = client.post("/pipeline/pcb-extraction", json=request)
        assert response.status_code == 400
        assert "invalid" in response.json()["detail"].lower()

    def test_extract_duplicate_task_id(self, client, sample_extraction_request):
        """Test extraction with duplicate task_id."""
        task_manager = get_task_manager()
        task_id = sample_extraction_request["task_id"]
        
        # Create task first
        task_manager.create_task(
            task_id=task_id,
            metadata={"task_name": "existing_task"}
        )
        
        # Try to create again
        response = client.post("/pipeline/pcb-extraction", json=sample_extraction_request)
        assert response.status_code == 409
        assert "already exists" in response.json()["detail"].lower() or "duplicate" in response.json()["detail"].lower()

    @patch("main._execute_pcb_extraction_task")
    def test_extract_success(self, mock_execute, client, sample_extraction_request, mock_minio_client):
        """Test successful extraction request."""
        # Mock the async task execution
        mock_execute.return_value = None
        
        response = client.post("/pipeline/pcb-extraction", json=sample_extraction_request)
        assert response.status_code == 200
        data = response.json()
        assert data["task_id"] == sample_extraction_request["task_id"]
        assert data["status"] == TaskStatus.PENDING.value
        assert "message" in data
        assert "created_at" in data

    @patch("main._execute_pcb_extraction_task")
    def test_extract_multiple_parameters(self, mock_execute, client, mock_minio_client):
        """Test extraction with multiple parameters."""
        # Get multiple valid parameter names
        valid_names = [spec.name for spec in list(PARAMETER_MAP.values())[:2]]
        
        request = {
            "task_id": "test_multi_123",
            "task_name": "test_multi",
            "file_list": ["bucket/file1.md"],
            "parameter_list": [{"name": name} for name in valid_names],
        }
        
        mock_execute.return_value = None
        
        response = client.post("/pipeline/pcb-extraction", json=request)
        assert response.status_code == 200
        data = response.json()
        assert data["task_id"] == "test_multi_123"


class TestRequestValidation:
    """Test request validation."""

    def test_missing_required_fields(self, client):
        """Test request with missing required fields."""
        # Missing task_id
        request = {
            "task_name": "test",
            "file_list": ["bucket/file1.md"],
            "parameter_list": [{"name": "层数"}],
        }
        response = client.post("/pipeline/pcb-extraction", json=request)
        assert response.status_code == 422  # Validation error

    def test_invalid_task_id_type(self, client, sample_parameter_name):
        """Test request with invalid task_id type."""
        request = {
            "task_id": 123,  # Should be string
            "task_name": "test",
            "file_list": ["bucket/file1.md"],
            "parameter_list": [{"name": sample_parameter_name}],
        }
        response = client.post("/pipeline/pcb-extraction", json=request)
        # FastAPI should handle type conversion or validation
        assert response.status_code in [200, 422]


class TestTaskLifecycle:
    """Test complete task lifecycle."""

    @patch("main._execute_pcb_extraction_task")
    def test_task_lifecycle(self, mock_execute, client, sample_extraction_request, mock_minio_client):
        """Test complete task lifecycle from creation to completion."""
        task_manager = get_task_manager()
        task_id = sample_extraction_request["task_id"]
        
        # Create task
        mock_execute.return_value = None
        response = client.post("/pipeline/pcb-extraction", json=sample_extraction_request)
        assert response.status_code == 200
        
        # Check status (should be PENDING)
        response = client.get(f"/tasks/{task_id}")
        assert response.status_code == 200
        assert response.json()["status"] == TaskStatus.PENDING.value
        
        # Check result (should return partial results)
        response = client.get(f"/tasks/{task_id}/result")
        assert response.status_code == 200
        data = response.json()
        assert data["task_name"] == sample_extraction_request["task_name"]
        assert data["parameters_processed"] == 0
        
        # Simulate task completion
        task_result = {
            "task_name": sample_extraction_request["task_name"],
            "parameters": {"layers": {"value": "8", "status": "completed"}},
            "executed_components": ["knowledge", "retrieval", "compression", "format"],
            "parameters_processed": 1,
            "execution_time": 1.5,
            "metrics": {},
        }
        task_manager.complete_task(task_id, task_result)
        
        # Check status (should be COMPLETED)
        response = client.get(f"/tasks/{task_id}")
        assert response.status_code == 200
        assert response.json()["status"] == TaskStatus.COMPLETED.value
        
        # Check result (should have completed parameters)
        response = client.get(f"/tasks/{task_id}/result")
        assert response.status_code == 200
        data = response.json()
        assert data["parameters_processed"] == 1
        assert "layers" in data["parameters"]

