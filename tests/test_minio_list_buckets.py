"""
Test cases for MinIOClient.list_buckets method.
"""

from __future__ import annotations

import logging
import pytest
from unittest.mock import Mock, patch, MagicMock
from minio.error import S3Error

from pcb_pipeline.utils.minio_client import MinIOClient
from pcb_pipeline.utils.logging import setup_logging

# Setup logging for tests
setup_logging(level="DEBUG")
logger = logging.getLogger(__name__)


class TestMinIOListBuckets:
    """Test cases for MinIOClient.list_buckets method."""

    @patch('pcb_pipeline.utils.minio_client.Minio')
    def test_list_buckets_success(self, mock_minio_class):
        """Test successful listing of buckets."""
        logger.info("Starting test: test_list_buckets_success")
        # Create mock bucket objects
        mock_bucket1 = Mock()
        mock_bucket1.name = "test-bucket-1"
        mock_bucket2 = Mock()
        mock_bucket2.name = "test-bucket-2"
        mock_bucket3 = Mock()
        mock_bucket3.name = "production-bucket"
        
        # Create mock client instance
        mock_client_instance = Mock()
        mock_client_instance.list_buckets.return_value = [
            mock_bucket1,
            mock_bucket2,
            mock_bucket3,
        ]
        mock_minio_class.return_value = mock_client_instance
        
        # Initialize MinIOClient
        client = MinIOClient(
            endpoint="localhost:9000",
            access_key="test_key",
            secret_key="test_secret",
        )
        
        # Execute list_buckets
        result = client.list_buckets()
        
        # Assertions
        logger.debug(f"List buckets result: {result}")
        assert isinstance(result, list)
        assert len(result) == 3
        assert "test-bucket-1" in result
        assert "test-bucket-2" in result
        assert "production-bucket" in result
        mock_client_instance.list_buckets.assert_called_once()
        logger.info("Test passed: test_list_buckets_success")

    @patch('pcb_pipeline.utils.minio_client.Minio')
    def test_list_buckets_empty(self, mock_minio_class):
        """Test listing buckets when no buckets exist."""
        logger.info("Starting test: test_list_buckets_empty")
        # Create mock client instance with empty bucket list
        mock_client_instance = Mock()
        mock_client_instance.list_buckets.return_value = []
        mock_minio_class.return_value = mock_client_instance
        
        # Initialize MinIOClient
        client = MinIOClient(
            endpoint="localhost:9000",
            access_key="test_key",
            secret_key="test_secret",
        )
        
        # Execute list_buckets
        result = client.list_buckets()
        
        # Assertions
        logger.debug(f"List buckets result (empty): {result}")
        assert isinstance(result, list)
        assert len(result) == 0
        assert result == []
        mock_client_instance.list_buckets.assert_called_once()
        logger.info("Test passed: test_list_buckets_empty")

    @patch('pcb_pipeline.utils.minio_client.Minio')
    def test_list_buckets_single_bucket(self, mock_minio_class):
        """Test listing buckets when only one bucket exists."""
        logger.info("Starting test: test_list_buckets_single_bucket")
        # Create mock bucket object
        mock_bucket = Mock()
        mock_bucket.name = "single-bucket"
        
        # Create mock client instance
        mock_client_instance = Mock()
        mock_client_instance.list_buckets.return_value = [mock_bucket]
        mock_minio_class.return_value = mock_client_instance
        
        # Initialize MinIOClient
        client = MinIOClient(
            endpoint="localhost:9000",
            access_key="test_key",
            secret_key="test_secret",
        )
        
        # Execute list_buckets
        result = client.list_buckets()
        
        # Assertions
        logger.debug(f"List buckets result (single): {result}")
        assert isinstance(result, list)
        assert len(result) == 1
        assert result == ["single-bucket"]
        mock_client_instance.list_buckets.assert_called_once()
        logger.info("Test passed: test_list_buckets_single_bucket")

    @patch('pcb_pipeline.utils.minio_client.Minio')
    def test_list_buckets_s3_error(self, mock_minio_class):
        """Test list_buckets when S3Error is raised."""
        logger.info("Starting test: test_list_buckets_s3_error")
        # Create a simple exception class that mimics S3Error
        class MockS3Error(Exception):
            def __init__(self, message, code):
                super().__init__(message)
                self.code = code
                self.message = message
        
        # Create mock client instance that raises S3Error
        mock_client_instance = Mock()
        mock_s3_error = MockS3Error("Access Denied", "AccessDenied")
        mock_client_instance.list_buckets.side_effect = mock_s3_error
        mock_minio_class.return_value = mock_client_instance
        
        # Initialize MinIOClient
        client = MinIOClient(
            endpoint="localhost:9000",
            access_key="test_key",
            secret_key="test_secret",
        )
        
        # Execute list_buckets and expect S3Error to be raised
        with pytest.raises(Exception) as exc_info:
            client.list_buckets()
        
        # Assertions
        logger.debug(f"Caught exception with code: {exc_info.value.code}")
        assert exc_info.value.code == "AccessDenied"
        mock_client_instance.list_buckets.assert_called_once()
        logger.info("Test passed: test_list_buckets_s3_error")

    @patch('pcb_pipeline.utils.minio_client.Minio')
    def test_list_buckets_connection_error(self, mock_minio_class):
        """Test list_buckets when connection error occurs."""
        logger.info("Starting test: test_list_buckets_connection_error")
        # Create a simple exception class that mimics S3Error
        class MockS3Error(Exception):
            def __init__(self, message, code):
                super().__init__(message)
                self.code = code
                self.message = message
        
        # Create mock client instance that raises connection error
        mock_client_instance = Mock()
        mock_s3_error = MockS3Error("Connection failed", "ConnectionError")
        mock_client_instance.list_buckets.side_effect = mock_s3_error
        mock_minio_class.return_value = mock_client_instance
        
        # Initialize MinIOClient
        client = MinIOClient(
            endpoint="localhost:9000",
            access_key="test_key",
            secret_key="test_secret",
        )
        
        # Execute list_buckets and expect S3Error to be raised
        with pytest.raises(Exception) as exc_info:
            client.list_buckets()
        
        # Assertions
        logger.debug(f"Caught exception with code: {exc_info.value.code}")
        assert exc_info.value.code == "ConnectionError"
        mock_client_instance.list_buckets.assert_called_once()
        logger.info("Test passed: test_list_buckets_connection_error")

    @patch('pcb_pipeline.utils.minio_client.Minio')
    def test_list_buckets_bucket_name_extraction(self, mock_minio_class):
        """Test that bucket names are correctly extracted from bucket objects."""
        logger.info("Starting test: test_list_buckets_bucket_name_extraction")
        # Create mock bucket objects with different name formats
        buckets = []
        for name in ["bucket-1", "my-bucket", "test_123", "UPPERCASE-BUCKET"]:
            mock_bucket = Mock()
            mock_bucket.name = name
            buckets.append(mock_bucket)
        
        # Create mock client instance
        mock_client_instance = Mock()
        mock_client_instance.list_buckets.return_value = buckets
        mock_minio_class.return_value = mock_client_instance
        
        # Initialize MinIOClient
        client = MinIOClient(
            endpoint="localhost:9000",
            access_key="test_key",
            secret_key="test_secret",
        )
        
        # Execute list_buckets
        result = client.list_buckets()
        
        # Assertions
        logger.debug(f"List buckets result (name extraction): {result}")
        assert len(result) == 4
        assert all(isinstance(name, str) for name in result)
        assert "bucket-1" in result
        assert "my-bucket" in result
        assert "test_123" in result
        assert "UPPERCASE-BUCKET" in result
        logger.info("Test passed: test_list_buckets_bucket_name_extraction")

