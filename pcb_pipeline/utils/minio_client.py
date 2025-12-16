"""
MinIO client utilities for downloading files from MinIO storage.

Provides a simple interface to download files from MinIO buckets.
"""

from __future__ import annotations

from typing import Optional

try:
    from minio import Minio
    from minio.error import S3Error
except ImportError:
    Minio = None  # type: ignore
    S3Error = Exception  # type: ignore

from .config import get_config
from .logging import get_logger

logger = get_logger(__name__)


class MinIOClient:
    """
    MinIO client wrapper for downloading files.
    
    Supports configuration via config.yaml or environment variables.
    """

    def __init__(
        self,
        endpoint: Optional[str] = None,
        access_key: Optional[str] = None,
        secret_key: Optional[str] = None,
        secure: Optional[bool] = None,
    ) -> None:
        """
        Initialize MinIO client.
        
        Args:
            endpoint: MinIO server endpoint (e.g., "localhost:9000")
            access_key: MinIO access key
            secret_key: MinIO secret key
            secure: Whether to use HTTPS (default: False)
        """
        if Minio is None:
            raise ImportError(
                "minio package is required. Install with: pip install minio"
            )
        
        config = get_config()
        
        self.endpoint = endpoint or config.minio_endpoint
        self.access_key = access_key or config.minio_access_key
        self.secret_key = secret_key or config.minio_secret_key
        self.secure = secure if secure is not None else (config.minio_secure if hasattr(config, 'minio_secure') else False)
        
        if not self.endpoint:
            raise ValueError("MinIO endpoint is required")
        if not self.access_key:
            raise ValueError("MinIO access_key is required")
        if not self.secret_key:
            raise ValueError("MinIO secret_key is required")
        
        self._client: Optional[Minio] = None

    @property
    def client(self) -> Minio:
        """Lazy initialization of MinIO client."""
        if self._client is None:
            self._client = Minio(
                endpoint=self.endpoint,
                access_key=self.access_key,
                secret_key=self.secret_key,
                secure=self.secure,
            )
            logger.debug(f"Initialized MinIO client for endpoint: {self.endpoint}")
        return self._client

    def list_buckets(self) -> list[str]:
        """
        List all buckets in MinIO.
        
        Returns:
            List of bucket names
        """
        try:
            buckets = self.client.list_buckets()
            bucket_names = [bucket.name for bucket in buckets]
            logger.debug(f"Found {len(bucket_names)} buckets: {bucket_names}")
            return bucket_names
        except S3Error as e:
            logger.error(f"Failed to list buckets: {e}")
            raise

    def bucket_exists(self, bucket_name: str) -> bool:
        """
        Check if a bucket exists.
        
        Args:
            bucket_name: Name of the bucket to check
            
        Returns:
            True if bucket exists, False otherwise
        """
        try:
            return self.client.bucket_exists(bucket_name)
        except S3Error as e:
            logger.error(f"Failed to check if bucket {bucket_name} exists: {e}")
            return False

    def create_bucket(self, bucket_name: str) -> bool:
        """
        Create a bucket if it doesn't exist.
        
        Args:
            bucket_name: Name of the bucket to create
            
        Returns:
            True if bucket was created or already exists, False if creation failed
        """
        try:
            # Check if bucket already exists
            if self.client.bucket_exists(bucket_name):
                logger.info(f"Bucket '{bucket_name}' already exists")
                return True
            
            # Create the bucket
            self.client.make_bucket(bucket_name)
            logger.info(f"Successfully created bucket '{bucket_name}'")
            return True
        except S3Error as e:
            error_code = getattr(e, 'code', 'Unknown')
            logger.error(
                f"Failed to create bucket '{bucket_name}': {e} "
                f"(Error code: {error_code})"
            )
            return False

    def download_file(
        self,
        bucket_name: str,
        object_name: str,
        file_path: Optional[str] = None,
    ) -> bytes:
        """
        Download a file from MinIO.
        
        Args:
            bucket_name: Name of the MinIO bucket
            object_name: Name/path of the object in the bucket
            file_path: Optional local file path to save the file (if None, returns bytes)
            
        Returns:
            File content as bytes
            
        Raises:
            S3Error: If download fails
        """
        try:
            logger.info(
                f"Attempting to download {bucket_name}/{object_name} from MinIO "
                f"(endpoint: {self.endpoint})"
            )
            
            # Check if bucket exists before attempting download
            if not self.bucket_exists(bucket_name):
                # List all available buckets for debugging
                available_buckets = self.list_buckets()
                error_msg = (
                    f"Bucket '{bucket_name}' does not exist. "
                    f"Available buckets: {available_buckets}. "
                    f"MinIO endpoint: {self.endpoint}, "
                    f"Access key: {self.access_key[:4]}***"
                )
                logger.error(error_msg)
                raise ValueError(error_msg)
            
            logger.debug(f"Bucket '{bucket_name}' exists, proceeding with download")
            
            if file_path:
                # Download to file
                self.client.fget_object(bucket_name, object_name, file_path)
                with open(file_path, "rb") as f:
                    content = f.read()
                logger.debug(f"Downloaded {bucket_name}/{object_name} to {file_path}")
                return content
            else:
                # Download to memory
                response = self.client.get_object(bucket_name, object_name)
                content = response.read()
                response.close()
                response.release_conn()
                logger.debug(f"Downloaded {bucket_name}/{object_name} ({len(content)} bytes)")
                return content
        except S3Error as e:
            # Provide more detailed error information
            error_code = getattr(e, 'code', 'Unknown')
            error_message = str(e)
            logger.error(
                f"Failed to download {bucket_name}/{object_name}: {error_message} "
                f"(Error code: {error_code}). "
                f"MinIO endpoint: {self.endpoint}, "
                f"Bucket: {bucket_name}, Object: {object_name}"
            )
            
            # If bucket doesn't exist, list available buckets
            if 'bucket' in error_message.lower() and 'not exist' in error_message.lower():
                try:
                    available_buckets = self.list_buckets()
                    logger.error(f"Available buckets: {available_buckets}")
                except Exception:
                    pass  # Don't fail if listing buckets also fails
            
            raise

    def upload_file(
        self,
        bucket_name: str,
        object_name: str,
        file_path: str,
    ) -> bool:
        """
        Upload a file to MinIO.
        
        Args:
            bucket_name: Name of the MinIO bucket
            object_name: Name/path of the object in the bucket
            file_path: Local file path to upload
            
        Returns:
            True if upload succeeds, False otherwise
        """
        try:
            logger.info(f"Uploading {file_path} to {bucket_name}/{object_name}")
            
            # Ensure bucket exists
            if not self.bucket_exists(bucket_name):
                logger.info(f"Bucket '{bucket_name}' does not exist, creating it...")
                if not self.create_bucket(bucket_name):
                    logger.error(f"Failed to create bucket '{bucket_name}'")
                    return False
            
            # Upload file
            self.client.fput_object(bucket_name, object_name, file_path)
            logger.info(f"Successfully uploaded {file_path} to {bucket_name}/{object_name}")
            return True
        except S3Error as e:
            error_code = getattr(e, 'code', 'Unknown')
            logger.error(
                f"Failed to upload {file_path} to {bucket_name}/{object_name}: {e} "
                f"(Error code: {error_code})"
            )
            return False
        except FileNotFoundError:
            logger.error(f"File not found: {file_path}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error uploading {file_path}: {e}")
            return False

    def parse_minio_path(self, minio_path: str) -> tuple[str, str]:
        """
        Parse MinIO path into bucket and object name.
        
        Supports formats:
        - "bucket/object/path"
        - "s3://bucket/object/path"
        - "minio://bucket/object/path"
        
        Args:
            minio_path: MinIO path string
            
        Returns:
            Tuple of (bucket_name, object_name)
        """
        # Remove protocol prefix if present
        path = minio_path
        for prefix in ["s3://", "minio://"]:
            if path.startswith(prefix):
                path = path[len(prefix):]
                break
        
        # Split into bucket and object
        parts = path.split("/", 1)
        if len(parts) != 2:
            raise ValueError(
                f"Invalid MinIO path format: {minio_path}. "
                f"Expected format: bucket/object/path or s3://bucket/object/path"
            )
        
        bucket_name, object_name = parts
        return bucket_name, object_name


# Global MinIO client instance
_global_minio_client: Optional[MinIOClient] = None


def get_minio_client() -> MinIOClient:
    """Get the global MinIO client instance."""
    global _global_minio_client
    if _global_minio_client is None:
        _global_minio_client = MinIOClient()
    return _global_minio_client

