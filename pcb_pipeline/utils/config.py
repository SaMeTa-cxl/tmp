"""
Configuration management for PCB pipeline.

Provides YAML file, environment variable loading and configuration defaults.
Includes configuration validation.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Optional

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore

from .exceptions import ConfigurationError
from .logging import get_logger

logger = get_logger(__name__)


@dataclass
class PipelineConfig:
    """Configuration for PCB pipeline."""

    # OpenAI settings
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4o-mini"
    openai_base_url: Optional[str] = None
    openai_temperature: Optional[float] = None
    openai_max_tokens: Optional[int] = None
    openai_no_think: bool = False  # Enable no_think mode (disable thinking process)

    # Chroma settings
    chroma_persist_directory: str = "storage/chroma"
    chroma_collection_name: str = "pcb_docs"
    chroma_result_key: str = "chroma_results"  # Key to store Chroma results

    # Embedding API settings
    embedding_base_url: Optional[str] = None
    embedding_api_key: Optional[str] = None
    embedding_model: str = "Qwen3-Embedding-0.6B"
    embedding_top_k: Optional[int] = None  # Optional: limit number of results for embedding operations
    
    # Rerank API settings
    rerank_base_url: Optional[str] = None
    rerank_api_key: Optional[str] = None
    rerank_model: Optional[str] = None
    rerank_top_n: Optional[int] = None

    # Text splitting settings
    chunk_size: int = 500
    chunk_overlap: int = 50
    min_chunk_size: int = 100  # Minimum size of text chunks (smaller chunks will be merged)
    
    # Tokenizer settings
    tokenizer_local_path: Optional[str] = None  # Local path to Qwen3-32B tokenizer

    # Retrieval settings
    bm25_top_k: int = 5

    # Compression settings
    compression_max_context: int = 8
    compression_system_prompt: str = (
        "You are an assistant that analyzes retrieved PCB knowledge and provides reasoning with source citations."
    )

    # Format settings
    format_default: str = "json"
    format_allowed_formats: list[str] = field(default_factory=lambda: ["json"])
    format_system_prompt: str = "You are a formatting assistant for PCB parameter summaries."

    # Logging settings
    log_level: str = "INFO"
    log_file: Optional[Path] = None
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s"
    log_date_format: str = "%Y-%m-%d %H:%M:%S"

    # Pipeline settings
    prompt_version: str = "latest"
    skip_knowledge_stage_default: bool = False
    
    # Performance settings
    parallel_processing_default: bool = False
    max_parallel_default: int = 4

    # MinIO settings
    minio_endpoint: Optional[str] = None
    minio_access_key: Optional[str] = None
    minio_secret_key: Optional[str] = None
    minio_secure: bool = False
    
    # Results output settings
    results_directory: str = "results"  # Directory to save pipeline results
    
    # MLflow tracking settings
    mlflow_enabled: bool = False  # Enable/disable MLflow tracking
    mlflow_tracking_uri: Optional[str] = None  # MLflow tracking server URI
    mlflow_experiment_name: str = "PCB_Extraction"  # Default experiment name
    mlflow_run_name_template: str = "{task_name}"  # Run name template, {task_name} will be replaced
    mlflow_pipeline_tag: str = "pcb_parameter_extraction"  # Tag to identify the pipeline

    def validate(self) -> None:
        """
        Validate configuration values.
        
        Raises:
            ConfigurationError: If validation fails
        """
        errors = []
        
        # Validate numeric ranges
        if self.chunk_size < 100:
            errors.append("chunk_size must be >= 100")
        if self.chunk_overlap < 0:
            errors.append("chunk_overlap must be >= 0")
        if self.chunk_overlap >= self.chunk_size:
            errors.append("chunk_overlap must be < chunk_size")
        if self.bm25_top_k < 1:
            errors.append("bm25_top_k must be >= 1")
        if self.compression_max_context < 1:
            errors.append("compression_max_context must be >= 1")
        if self.max_parallel_default < 1 or self.max_parallel_default > 64:
            errors.append("max_parallel_default must be between 1 and 64")
        
        # Validate log level
        valid_log_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if self.log_level.upper() not in valid_log_levels:
            errors.append(f"log_level must be one of {valid_log_levels}")
        
        # Validate format
        if self.format_default not in self.format_allowed_formats:
            errors.append(f"format_default must be one of {self.format_allowed_formats}")
        
        # Validate temperature if set
        if self.openai_temperature is not None:
            if not 0.0 <= self.openai_temperature <= 2.0:
                errors.append("openai_temperature must be between 0.0 and 2.0")
        
        if errors:
            raise ConfigurationError(
                f"Configuration validation failed:\n" + "\n".join(f"  - {e}" for e in errors)
            )

    @classmethod
    def from_yaml(cls, yaml_path: Path | str) -> PipelineConfig:
        """
        Load configuration from a YAML file.

        Args:
            yaml_path: Path to YAML configuration file.

        Returns:
            PipelineConfig instance with values from YAML file.
        """
        if yaml is None:
            raise ImportError(
                "PyYAML is required for YAML config loading. Install with: pip install pyyaml"
            )

        yaml_file = Path(yaml_path)
        if not yaml_file.exists():
            raise FileNotFoundError(f"Configuration file not found: {yaml_file}")

        with yaml_file.open(encoding="utf-8") as f:
            config_dict = yaml.safe_load(f) or {}

        # Extract nested config values
        openai_config = config_dict.get("openai", {})
        chroma_config = config_dict.get("chroma", {})
        text_config = config_dict.get("text_processing", {})
        retrieval_config = config_dict.get("retrieval", {})
        
        # Get embedding and rerank config from retrieval.embedding/rerank or fallback to old structures
        # Try new structure first (retrieval.embedding), then fallback to old structures
        embedding_config = (
            retrieval_config.get("embedding")
            or retrieval_config.get("chroma", {}).get("embedding")
            or config_dict.get("embedding", {})
        )
        # Try new structure first (retrieval.rerank), then fallback to old structures
        rerank_config = (
            retrieval_config.get("rerank")
            or retrieval_config.get("chroma", {}).get("rerank")
            or config_dict.get("rerank", {})
        )
        compression_config = config_dict.get("compression", {})
        format_config = config_dict.get("format", {})
        logging_config = config_dict.get("logging", {})
        pipeline_config = config_dict.get("pipeline", {})

        # Environment variables override YAML values
        config = cls(
            openai_api_key=os.getenv("OPENAI_API_KEY") or openai_config.get("api_key"),
            openai_model=os.getenv("OPENAI_MODEL") or openai_config.get("model", "gpt-4o-mini"),
            openai_base_url=os.getenv("OPENAI_BASE_URL") or openai_config.get("base_url"),
            openai_temperature=openai_config.get("temperature"),
            openai_max_tokens=openai_config.get("max_tokens"),
            openai_no_think=openai_config.get("no_think", False),
            chroma_persist_directory=os.getenv("CHROMA_PERSIST_DIRECTORY")
            or chroma_config.get("persist_directory", "storage/chroma"),
            chroma_collection_name=os.getenv("CHROMA_COLLECTION_NAME")
            or chroma_config.get("collection_name", "pcb_docs"),
            chroma_result_key=os.getenv("CHROMA_RESULT_KEY")
            or chroma_config.get("result_key", "chroma_results"),
            embedding_base_url=os.getenv("EMBEDDING_BASE_URL")
            or embedding_config.get("base_url"),
            embedding_api_key=os.getenv("EMBEDDING_API_KEY")
            or embedding_config.get("api_key"),
            embedding_model=os.getenv("EMBEDDING_MODEL")
            or embedding_config.get("model", "Qwen3-Embedding-0.6B"),
            embedding_top_k=(
                int(os.getenv("EMBEDDING_TOP_K"))
                if os.getenv("EMBEDDING_TOP_K")
                else embedding_config.get("top_k")
            ),
            rerank_base_url=os.getenv("RERANK_BASE_URL")
            or rerank_config.get("base_url"),
            rerank_api_key=os.getenv("RERANK_API_KEY")
            or rerank_config.get("api_key"),
            rerank_model=os.getenv("RERANK_MODEL")
            or rerank_config.get("model"),
            rerank_top_n=(
                int(os.getenv("RERANK_TOP_N"))
                if os.getenv("RERANK_TOP_N")
                else rerank_config.get("top_n")
            ),
            chunk_size=int(os.getenv("CHUNK_SIZE") or text_config.get("chunk_size", 500)),
            chunk_overlap=int(os.getenv("CHUNK_OVERLAP") or text_config.get("chunk_overlap", 50)),
            min_chunk_size=int(os.getenv("MIN_CHUNK_SIZE") or text_config.get("min_chunk_size", 100)),
            tokenizer_local_path=os.getenv("TOKENIZER_LOCAL_PATH") or text_config.get("tokenizer_local_path"),
            bm25_top_k=int(
                os.getenv("BM25_TOP_K")
                or retrieval_config.get("bm25", {}).get("top_k", 5)
            ),
            compression_max_context=int(
                os.getenv("COMPRESSION_MAX_CONTEXT")
                or compression_config.get("max_context", 8)
            ),
            compression_system_prompt=compression_config.get(
                "system_prompt",
                "You are an assistant that analyzes retrieved PCB knowledge and provides reasoning with source citations.",
            ),
            format_default=format_config.get("default_format", "markdown"),
            format_allowed_formats=format_config.get(
                "allowed_formats", ["json", "markdown", "table", "text"]
            ),
            format_system_prompt=format_config.get(
                "system_prompt",
                "You are a formatting assistant for PCB parameter summaries.",
            ),
            log_level=os.getenv("LOG_LEVEL") or logging_config.get("level", "INFO"),
            log_file=Path(os.getenv("LOG_FILE") or logging_config.get("file"))
            if os.getenv("LOG_FILE") or logging_config.get("file")
            else None,
            log_format=logging_config.get(
                "format", "%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s"
            ),
            log_date_format=logging_config.get("date_format", "%Y-%m-%d %H:%M:%S"),
            prompt_version=pipeline_config.get("prompt_version", "latest"),
            skip_knowledge_stage_default=pipeline_config.get(
                "skip_knowledge_stage_default", False
            ),
            parallel_processing_default=pipeline_config.get(
                "parallel_processing_default", False
            ),
            max_parallel_default=pipeline_config.get("max_parallel_default", 4),
            minio_endpoint=os.getenv("MINIO_ENDPOINT")
            or config_dict.get("minio", {}).get("endpoint"),
            minio_access_key=os.getenv("MINIO_ACCESS_KEY")
            or config_dict.get("minio", {}).get("access_key"),
            minio_secret_key=os.getenv("MINIO_SECRET_KEY")
            or config_dict.get("minio", {}).get("secret_key"),
            minio_secure=os.getenv("MINIO_SECURE", "false").lower() == "true"
            or config_dict.get("minio", {}).get("secure", False),
            results_directory=os.getenv("RESULTS_DIRECTORY")
            or config_dict.get("results", {}).get("directory", "results"),
            mlflow_enabled=os.getenv("MLFLOW_ENABLED", "false").lower() == "true"
            or config_dict.get("mlflow", {}).get("enabled", False),
            mlflow_tracking_uri=os.getenv("MLFLOW_TRACKING_URI")
            or config_dict.get("mlflow", {}).get("tracking_uri"),
            mlflow_experiment_name=os.getenv("MLFLOW_EXPERIMENT_NAME")
            or config_dict.get("mlflow", {}).get("experiment_name", "PCB_Extraction"),
            mlflow_run_name_template=os.getenv("MLFLOW_RUN_NAME")
            or config_dict.get("mlflow", {}).get("run_name_template", "{task_name}"),
            mlflow_pipeline_tag=os.getenv("MLFLOW_PIPELINE_TAG")
            or config_dict.get("mlflow", {}).get("pipeline_tag", "pcb_parameter_extraction"),
        )
        
        # Validate configuration
        try:
            config.validate()
        except ConfigurationError as e:
            logger.warning(f"Configuration validation warnings: {e}")
            # Don't raise, just log warning
        
        return config

    @classmethod
    def from_env(cls) -> PipelineConfig:
        """
        Load configuration from environment variables.

        Returns:
            PipelineConfig instance with values from environment or defaults.
        """
        config = cls(
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            openai_base_url=os.getenv("OPENAI_BASE_URL"),
            openai_temperature=float(os.getenv("OPENAI_TEMPERATURE"))
            if os.getenv("OPENAI_TEMPERATURE")
            else None,
            openai_max_tokens=int(os.getenv("OPENAI_MAX_TOKENS"))
            if os.getenv("OPENAI_MAX_TOKENS")
            else None,
            openai_no_think=os.getenv("OPENAI_NO_THINK", "false").lower() in ("true", "1", "yes"),
            chroma_persist_directory=os.getenv(
                "CHROMA_PERSIST_DIRECTORY", "storage/chroma"
            ),
            chroma_collection_name=os.getenv("CHROMA_COLLECTION_NAME", "pcb_docs"),
            chroma_result_key=os.getenv("CHROMA_RESULT_KEY", "chroma_results"),
            embedding_base_url=os.getenv("EMBEDDING_BASE_URL"),
            embedding_api_key=os.getenv("EMBEDDING_API_KEY"),
            embedding_model=os.getenv("EMBEDDING_MODEL", "Qwen3-Embedding-0.6B"),
            embedding_top_k=int(os.getenv("EMBEDDING_TOP_K")) if os.getenv("EMBEDDING_TOP_K") else None,
            rerank_base_url=os.getenv("RERANK_BASE_URL"),
            rerank_api_key=os.getenv("RERANK_API_KEY"),
            rerank_model=os.getenv("RERANK_MODEL"),
            rerank_top_n=int(os.getenv("RERANK_TOP_N")) if os.getenv("RERANK_TOP_N") else None,
            chunk_size=int(os.getenv("CHUNK_SIZE", "500")),
            chunk_overlap=int(os.getenv("CHUNK_OVERLAP", "50")),
            min_chunk_size=int(os.getenv("MIN_CHUNK_SIZE", "100")),
            tokenizer_local_path=os.getenv("TOKENIZER_LOCAL_PATH"),
            bm25_top_k=int(os.getenv("BM25_TOP_K", "5")),
            compression_max_context=int(os.getenv("COMPRESSION_MAX_CONTEXT", "8")),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            log_file=Path(os.getenv("LOG_FILE")) if os.getenv("LOG_FILE") else None,
            parallel_processing_default=os.getenv("PARALLEL_PROCESSING_DEFAULT", "false").lower() == "true",
            max_parallel_default=int(os.getenv("MAX_PARALLEL_DEFAULT", "4")),
            minio_endpoint=os.getenv("MINIO_ENDPOINT"),
            minio_access_key=os.getenv("MINIO_ACCESS_KEY"),
            minio_secret_key=os.getenv("MINIO_SECRET_KEY"),
            minio_secure=os.getenv("MINIO_SECURE", "false").lower() == "true",
            results_directory=os.getenv("RESULTS_DIRECTORY", "results"),
            mlflow_enabled=os.getenv("MLFLOW_ENABLED", "false").lower() == "true",
            mlflow_tracking_uri=os.getenv("MLFLOW_TRACKING_URI"),
            mlflow_experiment_name=os.getenv("MLFLOW_EXPERIMENT_NAME", "PCB_Extraction"),
            mlflow_run_name_template=os.getenv("MLFLOW_RUN_NAME", "{task_name}"),
            mlflow_pipeline_tag=os.getenv("MLFLOW_PIPELINE_TAG", "pcb_parameter_extraction"),
        )
        
        # Validate configuration
        try:
            config.validate()
        except ConfigurationError as e:
            logger.warning(f"Configuration validation warnings: {e}")
        
        return config


# Global config instance
_config: Optional[PipelineConfig] = None


def get_config(config_file: Optional[Path | str] = None) -> PipelineConfig:
    """
    Get the global configuration instance.

    Args:
        config_file: Optional path to YAML config file. If provided, loads from YAML.
                    Otherwise, loads from environment variables.

    Returns:
        PipelineConfig instance.
    """
    global _config
    if _config is None:
        if config_file:
            _config = PipelineConfig.from_yaml(config_file)
        else:
            # Try to load from default config.yaml if it exists
            default_config = Path("config.yaml")
            if default_config.exists():
                try:
                    _config = PipelineConfig.from_yaml(default_config)
                except Exception:
                    # Fallback to environment if YAML loading fails
                    _config = PipelineConfig.from_env()
            else:
                _config = PipelineConfig.from_env()
    return _config


def set_config(config: PipelineConfig) -> None:
    """
    Set the global configuration instance.

    Args:
        config: PipelineConfig instance to use.
    """
    global _config
    _config = config
