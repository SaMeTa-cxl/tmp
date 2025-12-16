# Test Suite

This directory contains comprehensive tests for the PCB parameter extraction pipeline.

## Test Structure

### Unit Tests
- `test_config.py` - Configuration management tests
- `test_core.py` - Core pipeline components tests
- `test_nodes.py` - Individual node tests
- `test_utils.py` - Utility functions tests

### API Tests
- `test_api.py` - FastAPI endpoint tests (unit tests with mocks)
- `test_api_integration.py` - Integration tests for API endpoints

## Running Tests

### Run all tests
```bash
pytest
```

### Run specific test file
```bash
pytest tests/test_api.py
```

### Run with coverage
```bash
pytest --cov=pcb_pipeline --cov-report=html
```

### Run with verbose output
```bash
pytest -v
```

## Test Fixtures

Common fixtures are defined in `conftest.py`:
- `client` - FastAPI TestClient instance
- `sample_parameter_name` - Valid parameter name for testing
- `sample_extraction_request` - Sample PCB extraction request payload
- `mock_minio_client` - Mocked MinIO client
- `cleanup_tasks` - Automatic task cleanup after each test

## Test Coverage

The test suite covers:
- ✅ Root and health endpoints
- ✅ Metrics endpoints
- ✅ Task management (create, status, result)
- ✅ PCB extraction endpoint validation
- ✅ Error handling (invalid requests, missing tasks, etc.)
- ✅ Task lifecycle (pending → running → completed)
- ✅ Concurrent task handling
- ✅ MinIO integration (mocked)
- ✅ Pipeline execution (mocked)

## Writing New Tests

When adding new tests:
1. Use appropriate fixtures from `conftest.py`
2. Mock external dependencies (MinIO, LLM calls, etc.)
3. Clean up tasks after tests (handled by `cleanup_tasks` fixture)
4. Follow the existing test structure and naming conventions

