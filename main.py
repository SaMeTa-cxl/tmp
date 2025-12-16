import asyncio
import os
import time
from typing import Any, Dict

# Disable ChromaDB telemetry to avoid posthog compatibility errors
# This must be set before importing chromadb or any modules that use it
os.environ.setdefault("ANONYMIZED_TELEMETRY", "False")
os.environ.setdefault("CHROMA_TELEMETRY_DISABLED", "True")

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from pcb_pipeline import PipelineResult
from pcb_pipeline.core.context import ExecutionContext
from pcb_pipeline.parameters import PARAMETER_MAP
from pcb_pipeline.pipelines import build_pcb_parameter_extraction_pipeline
from pcb_pipeline.utils.config import get_config
from pcb_pipeline.utils.health import get_health_status
from pcb_pipeline.utils.logging import setup_logging, get_logger
from pcb_pipeline.utils.metrics import get_metrics_collector, reset_metrics
from pcb_pipeline.utils.minio_client import get_minio_client
from pcb_pipeline.utils.task_manager import (
    TaskStatus,
    get_task_manager,
    TaskInfo,
)

# Load configuration (from config.yaml if exists, otherwise from environment)
config = get_config()

# Setup logging with config
setup_logging(
    level=config.log_level,
    log_file=config.log_file,
    format_string=config.log_format,
    date_format=config.log_date_format,
)
logger = get_logger(__name__)


app = FastAPI(
    title="PCB FastAPI Demo",
    description="A minimal FastAPI service to demo CRUD-style endpoints.",
    version="0.1.0",
)


class PCBExtractionRequest(BaseModel):
    task_id: str = Field(..., description="External task identifier. Must be unique.")
    task_name: str = Field(..., description="Name of the PCB task.")
    file_list: list[str] = Field(
        ...,
        description="List of file paths for the case. Files will be read and processed.",
    )
    parameter_list: list[Dict[str, Any]] = Field(
        default=[],
        description="List of parameter objects to extract from the case. Each object must have a 'name' key that matches registered parameter names exactly. Ignored if 'all' is True.",
    )
    all: bool = Field(
        default=False,
        description="If True, extract all registered parameters. When True, parameter_list is ignored.",
    )


class PCBExtractionResponse(BaseModel):
    task_name: str
    parameters: Dict[str, Dict]
    executed_components: list[str]
    parameters_processed: int
    execution_time: float = Field(default=0.0, description="Total execution time in seconds")
    metrics: Dict | None = Field(default=None, description="Execution metrics and statistics")


class TaskResponse(BaseModel):
    """Response for task submission."""

    task_id: str = Field(..., description="Unique task identifier")
    status: str = Field(..., description="Current task status")
    message: str = Field(..., description="Status message")
    created_at: float = Field(..., description="Task creation timestamp")


class TaskStatusResponse(BaseModel):
    """Response for task status query."""

    task_id: str
    status: str
    progress: float = Field(..., description="Task progress percentage (0-100)")
    created_at: float
    started_at: float | None = None
    completed_at: float | None = None
    duration: float | None = Field(None, description="Task duration in seconds")
    result: Dict[str, Any] | None = None
    error: str | None = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


@app.get("/")
async def root() -> Dict[str, str]:
    return {"message": "Hello from FastAPI!"}


@app.get("/health")
async def health_check(include_metrics: bool = True) -> Dict[str, Any]:
    """
    Health check endpoint for the pipeline system.
    
    Args:
        include_metrics: Whether to include execution metrics in the response
        
    Returns:
        Health status with system checks and optional metrics
    """
    health = get_health_status(include_metrics=include_metrics)
    return {
        "status": health.status,
        "version": health.version,
        "checks": health.checks,
        "metrics": health.metrics,
    }


@app.get("/metrics")
async def get_metrics() -> Dict[str, Any]:
    """
    Get execution metrics summary.
    
    Returns:
        Aggregated metrics including execution times, success rates, etc.
    """
    metrics_collector = get_metrics_collector()
    return metrics_collector.get_summary()


@app.post("/metrics/reset")
async def reset_metrics_endpoint() -> Dict[str, str]:
    """
    Reset all collected metrics.
    
    Returns:
        Confirmation message
    """
    reset_metrics()
    return {"message": "Metrics reset successfully"}


@app.get("/experiment/name")
async def get_experiment_name() -> Dict[str, str]:
    """
    Get the current MLflow experiment name.
    
    The experiment name is determined by:
    1. MLFLOW_EXPERIMENT_NAME environment variable (highest priority)
    2. mlflow.experiment_name in config.yaml
    3. Default value "PCB_Extraction" (fallback)
    
    Returns:
        Dictionary containing the current experiment name
    """
    config = get_config()
    experiment_name = config.mlflow_experiment_name
    return {
        "experiment_name": experiment_name,
        "source": "environment" if os.getenv("MLFLOW_EXPERIMENT_NAME") else "config"
    }


async def _execute_pcb_extraction_task(task_id: str, payload: PCBExtractionRequest) -> None:
    """
    Execute PCB extraction pipeline in the background.
    
    This function runs asynchronously and updates the task status.
    Reads files from file_list and processes them.
    """
    task_manager = get_task_manager()
    
    try:
        task_manager.start_task(task_id)
        logger.info(f"Starting PCB extraction task {task_id} for task_name: {payload.task_name}")
        
        # Read and combine files from file_list (MinIO paths)
        markdown_parts = []
        minio_client = get_minio_client()
        
        for minio_path in payload.file_list:
            try:
                # Parse MinIO path (format: bucket/object/path or s3://bucket/object/path)
                bucket_name, object_name = minio_client.parse_minio_path(minio_path)
                
                # Download file from MinIO
                content_bytes = minio_client.download_file(bucket_name, object_name)
                
                # Decode content (try UTF-8, fallback to other encodings if needed)
                try:
                    content = content_bytes.decode("utf-8")
                except UnicodeDecodeError:
                    # Try other common encodings
                    for encoding in ["gbk", "latin-1", "cp1252"]:
                        try:
                            content = content_bytes.decode(encoding)
                            logger.debug(f"Decoded {minio_path} using {encoding} encoding")
                            break
                        except UnicodeDecodeError:
                            continue
                    else:
                        # If all encodings fail, use UTF-8 with error handling
                        content = content_bytes.decode("utf-8", errors="replace")
                        logger.warning(f"Decoded {minio_path} with UTF-8 error replacement")
                
                # Extract filename from object path
                file_name = object_name.split("/")[-1] if "/" in object_name else object_name
                markdown_parts.append(f"# File: {file_name}\n\n{content}\n\n")
                logger.debug(f"Downloaded and read {minio_path} ({len(content)} characters)")
            except Exception as e:
                logger.error(f"Error downloading/reading file {minio_path}: {e}", exc_info=True)
                # Continue with other files even if one fails
        
        if not markdown_parts:
            raise ValueError("No valid files were read from file_list")
        
        markdown_text = "\n".join(markdown_parts)
        logger.info(f"Combined {len(markdown_parts)} files into {len(markdown_text)} characters")
        
        # Use task_id to create unique collection name for each task
        # This ensures each task has its own isolated data space, preventing data pollution
        collection_name = f"task_{task_id}"
        persist_directory = config.chroma_persist_directory
        
        context = ExecutionContext(
            metadata={"task_name": payload.task_name, "task_id": task_id},
            payload={
                "markdown_text": markdown_text,
                "query": "",  # Empty base query, will be augmented per parameter
                "persist_directory": persist_directory,
                "chroma_persist_directory": persist_directory,
                "collection_name": collection_name,
                "chroma_collection_name": collection_name,
                "chunk_size": config.chunk_size,
                "chunk_overlap": config.chunk_overlap,
                "min_chunk_size": config.min_chunk_size,
                "bm25_top_k": config.bm25_top_k,
                "embedding_base_url": config.embedding_base_url,
                "embedding_api_key": config.embedding_api_key,
                "embedding_model": config.embedding_model,
                "embedding_top_k": config.embedding_top_k,
                "rerank_base_url": config.rerank_base_url,
                "rerank_api_key": config.rerank_api_key,
                "rerank_model": config.rerank_model,
                "rerank_top_n": config.rerank_top_n,
                "openai_base_url": config.openai_base_url,
                "openai_api_key": config.openai_api_key,
                "openai_model": config.openai_model,
                "openai_temperature": config.openai_temperature,
                "openai_max_tokens": config.openai_max_tokens,
                "openai_no_think": config.openai_no_think,
            },
        )

        # Get parameter_ids from task metadata (converted from parameter_list)
        task_info = task_manager.get_task(task_id)
        parameter_ids = task_info.metadata.get("parameter_ids", [])
        
        pipeline = build_pcb_parameter_extraction_pipeline(
            parameter_ids=parameter_ids,
            skip_knowledge_stage=False,  # Always build knowledge base from files
            parallel_processing=config.parallel_processing_default,
            max_parallel=config.max_parallel_default,
        )

        result = await pipeline.run(context)
        logger.info(
            f"PCB extraction task {task_id} completed for task_name: {payload.task_name}. "
            f"Processed {result.metadata.get('parameters_processed', 0)} parameters."
        )
        
        # Store result
        task_result = {
            "task_name": payload.task_name,
            "parameters": result.payload,
            "executed_components": list(result.executed_components),
            "parameters_processed": result.metadata.get("parameters_processed", 0),
            "execution_time": result.execution_time,
            "metrics": result.metadata.get("metrics"),
        }
        
        task_manager.complete_task(task_id, task_result)
        
    except Exception as e:
        error_msg = str(e)
        logger.error(
            f"PCB extraction task {task_id} failed for task_name: {payload.task_name}. "
            f"Error: {error_msg}",
            exc_info=True,
        )
        task_manager.fail_task(task_id, error_msg)


@app.post("/pipeline/pcb-extraction", response_model=TaskResponse)
async def extract_pcb_parameters_full(payload: PCBExtractionRequest) -> TaskResponse:
    """
    Submit a PCB parameter extraction task for asynchronous processing.

    This endpoint immediately returns a task ID. The actual extraction runs
    in the background. Use the /tasks/{task_id} endpoint to check status and
    retrieve results.

    Stages:
    1. Knowledge Base Construction: Ingest markdown into vector store
    2. Retrieval: Hybrid BM25 + Chroma retrieval per parameter
    3. Compression: Summarize using parameter-specific prompts
    4. Format Conversion: Format results using parameter-specific format prompts
    """
    task_manager = get_task_manager()
    
    # Validate file_list
    if not payload.file_list:
        raise HTTPException(status_code=400, detail="file_list cannot be empty")
    
    # Handle parameter selection: either 'all' or 'parameter_list'
    if payload.all:
        # Use all registered parameters
        parameter_names = [spec.name for spec in PARAMETER_MAP.values()]
        logger.info(f"Using all {len(parameter_names)} registered parameters")
    else:
        # Validate parameter_list
        if not payload.parameter_list:
            raise HTTPException(status_code=400, detail="parameter_list cannot be empty when 'all' is False")
        
        # Extract parameter names from parameter_list
        parameter_names = []
        for param_item in payload.parameter_list:
            if not isinstance(param_item, dict):
                raise HTTPException(
                    status_code=400,
                    detail=f"Each element in parameter_list must be a dictionary. Found: {type(param_item).__name__}"
                )
            if "name" not in param_item:
                raise HTTPException(
                    status_code=400,
                    detail="Each element in parameter_list must have a 'name' key"
                )
            parameter_names.append(param_item["name"])
    
    # Validate parameter_names against registered parameters
    # Create a mapping from parameter name to parameter_id
    valid_parameter_names = {spec.name: spec.parameter_id for spec in PARAMETER_MAP.values()}
    invalid_parameter_names = [
        param_name for param_name in parameter_names
        if param_name not in valid_parameter_names
    ]
    
    if invalid_parameter_names:
        valid_list = ", ".join(sorted(valid_parameter_names.keys()))
        raise HTTPException(
            status_code=400,
            detail=(
                f"Invalid parameter names: {', '.join(invalid_parameter_names)}. "
                f"Valid parameter names are: {valid_list}"
            )
        )
    
    # Convert parameter_names to parameter_ids for internal processing
    parameter_ids = [valid_parameter_names[param_name] for param_name in parameter_names]
    
    # Build parameter_list format for metadata (for consistency)
    # If all=True, build parameter_list from all parameter names
    if payload.all:
        metadata_parameter_list = [{"name": name} for name in parameter_names]
    else:
        metadata_parameter_list = payload.parameter_list
    
    # Create task with external task_id
    try:
        task_id = task_manager.create_task(
            task_id=payload.task_id,
            metadata={
                "task_name": payload.task_name,
                "file_list": payload.file_list,
                "parameter_list": metadata_parameter_list,
                "parameter_names": parameter_names,  # Extracted names for reference
                "parameter_ids": parameter_ids,  # Store both for reference
                "all": payload.all,  # Store the 'all' flag for reference
            }
        )
    except ValueError as e:
        # Task ID already exists
        raise HTTPException(status_code=409, detail=str(e)) from e
    
    # Start background task
    asyncio.create_task(_execute_pcb_extraction_task(task_id, payload))
    
    task_info = task_manager.get_task(task_id)
    logger.info(f"Created PCB extraction task {task_id} for task_name: {payload.task_name}")
    
    return TaskResponse(
        task_id=task_id,
        status=task_info.status.value,
        message="Task submitted successfully. Use /tasks/{task_id} to check status.",
        created_at=task_info.created_at,
    )


@app.get("/tasks/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(task_id: str) -> TaskStatusResponse:
    """
    Get the status of an asynchronous task.
    
    Args:
        task_id: Task identifier returned from task submission
        
    Returns:
        Task status information including progress and result (if completed)
    """
    task_manager = get_task_manager()
    task_info = task_manager.get_task(task_id)
    
    if not task_info:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    
    return TaskStatusResponse(
        task_id=task_info.task_id,
        status=task_info.status.value,
        progress=task_info.progress,
        created_at=task_info.created_at,
        started_at=task_info.started_at,
        completed_at=task_info.completed_at,
        duration=task_info.duration,
        result=task_info.result,
        error=task_info.error,
        metadata=task_info.metadata,
    )


@app.get("/tasks/{task_id}/result", response_model=PCBExtractionResponse)
async def get_task_result(task_id: str) -> PCBExtractionResponse:
    """
    Get the result of a task, including incremental results while task is running.
    
    This endpoint returns partial results even if the task is still in progress.
    Parameters with status "pending" indicate they haven't been processed yet.
    
    Args:
        task_id: Task identifier
        
    Returns:
        Task result in the same format as the synchronous endpoint.
        Includes all completed parameters and pending parameters with status "pending".
    """
    task_manager = get_task_manager()
    task_info = task_manager.get_task(task_id)
    
    if not task_info:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    
    if task_info.status == TaskStatus.FAILED:
        raise HTTPException(
            status_code=500,
            detail=f"Task failed: {task_info.error}",
        )
    
    # Return partial results even if task is still running
    # Initialize result structure if not exists
    if task_info.result is None:
        task_info.result = {
            "task_name": task_info.metadata.get("task_name", ""),
            "parameters": {},
            "executed_components": [],
            "parameters_processed": 0,
            "execution_time": 0.0,
            "metrics": {},
        }
    
    result = task_info.result
    
    # If task is completed, use final execution_time
    # Otherwise, calculate current duration
    execution_time = result.get("execution_time", 0.0)
    if task_info.status == TaskStatus.RUNNING and task_info.started_at:
        execution_time = time.time() - task_info.started_at
    
    return PCBExtractionResponse(
        task_name=result.get("task_name", task_info.metadata.get("task_name", "")),
        parameters=result.get("parameters", {}),
        executed_components=result.get("executed_components", []),
        parameters_processed=result.get("parameters_processed", 0),
        execution_time=execution_time,
        metrics=result.get("metrics"),
    )

