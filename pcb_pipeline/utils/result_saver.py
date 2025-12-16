"""
Result saving utilities for PCB parameter extraction pipeline.

Provides functionality to save pipeline results to files for inspection and validation.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

from ..core.pipeline import PipelineResult
from .config import get_config
from .logging import get_logger
from .helpers import ensure_directory

logger = get_logger(__name__)


def save_pipeline_result(
    result: PipelineResult,
    task_name: Optional[str] = None,
    task_id: Optional[str] = None,
    output_dir: Optional[Path | str] = None,
    output_format: str = "json",
) -> Path:
    """
    Save pipeline result to a file for inspection and validation.
    
    Args:
        result: PipelineResult to save
        task_name: Task name (used in filename if provided)
        task_id: Task ID (used in filename if provided)
        output_dir: Output directory (default: results/ from config or "results/")
        output_format: Output format ("json" or "jsonl")
        
    Returns:
        Path to the saved file
        
    Raises:
        ValueError: If output_format is not supported
        IOError: If file cannot be written
    """
    # Determine output directory
    if output_dir is None:
        config = get_config()
        # Get base results directory from config, fallback to default
        base_results_dir = getattr(config, "results_directory", "results")
        # Get experiment_name from config and append to results directory
        experiment_name = getattr(config, "mlflow_experiment_name", None)
        if experiment_name:
            # Sanitize experiment_name for directory name (remove invalid characters)
            safe_experiment_name = "".join(c for c in experiment_name if c.isalnum() or c in ("-", "_", "."))
            if safe_experiment_name != experiment_name:
                logger.warning(
                    f"Experiment name sanitized: '{experiment_name}' -> '{safe_experiment_name}' "
                    f"(removed invalid characters for directory name)"
                )
            output_dir = Path(base_results_dir) / safe_experiment_name
            logger.debug(f"Using output directory: {output_dir} (experiment: {experiment_name})")
        else:
            output_dir = Path(base_results_dir)
            logger.debug(f"Using output directory: {output_dir} (no experiment_name configured)")
    else:
        output_dir = Path(output_dir)
    
    ensure_directory(output_dir)
    
    # Generate filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename_parts = []
    
    if task_name:
        # Sanitize task_name for filename (remove invalid characters)
        safe_task_name = "".join(c for c in task_name if c.isalnum() or c in ("-", "_"))[:50]
        filename_parts.append(safe_task_name)
    
    if task_id:
        # Use last 8 chars of task_id for brevity
        short_task_id = task_id[-8:] if len(task_id) > 8 else task_id
        filename_parts.append(short_task_id)
    
    filename_parts.append(timestamp)
    
    # Add format extension
    if output_format == "json":
        extension = "json"
    elif output_format == "jsonl":
        extension = "jsonl"
    else:
        raise ValueError(f"Unsupported output_format: {output_format}. Supported: 'json', 'jsonl'")
    
    filename = "_".join(filename_parts) + f".{extension}"
    file_path = output_dir / filename
    
    # Prepare data for saving
    save_data = {
        "task_name": task_name,
        "task_id": task_id,
        "timestamp": timestamp,
        "execution_time": result.execution_time,
        "parameters_processed": result.metadata.get("parameters_processed", 0),
        "executed_components": list(result.executed_components),
        "metadata": result.metadata,
        "parameters": result.payload,
    }
    
    # Save to file
    try:
        if output_format == "json":
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(save_data, f, indent=2, ensure_ascii=False)
        elif output_format == "jsonl":
            # JSONL format: one JSON object per line
            with open(file_path, "w", encoding="utf-8") as f:
                # Write summary line
                summary = {
                    "type": "summary",
                    "task_name": task_name,
                    "task_id": task_id,
                    "timestamp": timestamp,
                    "execution_time": result.execution_time,
                    "parameters_processed": result.metadata.get("parameters_processed", 0),
                }
                f.write(json.dumps(summary, ensure_ascii=False) + "\n")
                # Write each parameter result as a separate line
                for param_id, param_data in result.payload.items():
                    param_line = {
                        "type": "parameter",
                        "parameter_id": param_id,
                        **param_data,
                    }
                    f.write(json.dumps(param_line, ensure_ascii=False) + "\n")
        
        logger.info(f"Pipeline result saved to: {file_path}")
        return file_path
        
    except Exception as e:
        logger.error(f"Failed to save pipeline result to {file_path}: {e}", exc_info=True)
        raise IOError(f"Failed to save result file: {e}") from e


def save_result_summary(
    result: PipelineResult,
    task_name: Optional[str] = None,
    output_dir: Optional[Path | str] = None,
) -> Path:
    """
    Save a human-readable summary of the pipeline result.
    
    Args:
        result: PipelineResult to summarize
        task_name: Task name (used in filename)
        output_dir: Output directory (default: results/ from config or "results/")
        
    Returns:
        Path to the saved summary file
    """
    # Determine output directory
    if output_dir is None:
        config = get_config()
        # Get base results directory from config, fallback to default
        base_results_dir = getattr(config, "results_directory", "results")
        # Get experiment_name from config and append to results directory
        experiment_name = getattr(config, "mlflow_experiment_name", None)
        if experiment_name:
            # Sanitize experiment_name for directory name (remove invalid characters)
            safe_experiment_name = "".join(c for c in experiment_name if c.isalnum() or c in ("-", "_", "."))
            if safe_experiment_name != experiment_name:
                logger.warning(
                    f"Experiment name sanitized: '{experiment_name}' -> '{safe_experiment_name}' "
                    f"(removed invalid characters for directory name)"
                )
            output_dir = Path(base_results_dir) / safe_experiment_name
            logger.debug(f"Using output directory: {output_dir} (experiment: {experiment_name})")
        else:
            output_dir = Path(base_results_dir)
            logger.debug(f"Using output directory: {output_dir} (no experiment_name configured)")
    else:
        output_dir = Path(output_dir)
    
    ensure_directory(output_dir)
    
    # Generate filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    task_part = f"{task_name}_" if task_name else ""
    filename = f"{task_part}{timestamp}_summary.txt"
    file_path = output_dir / filename
    
    # Generate summary text
    lines = []
    lines.append("=" * 80)
    lines.append("PCB Parameter Extraction Pipeline - Result Summary")
    lines.append("=" * 80)
    lines.append("")
    
    if task_name:
        lines.append(f"Task Name: {task_name}")
    lines.append(f"Timestamp: {timestamp}")
    lines.append(f"Execution Time: {result.execution_time:.2f} seconds")
    lines.append(f"Parameters Processed: {result.metadata.get('parameters_processed', 0)}")
    lines.append(f"Executed Components: {len(result.executed_components)}")
    lines.append("")
    
    # Metrics summary
    metrics = result.metadata.get("metrics", {})
    if metrics:
        lines.append("Metrics:")
        lines.append("-" * 80)
        for key, value in metrics.items():
            if isinstance(value, float):
                lines.append(f"  {key}: {value:.4f}")
            else:
                lines.append(f"  {key}: {value}")
        lines.append("")
    
    # Parameters summary
    lines.append("Parameters:")
    lines.append("-" * 80)
    for param_id, param_data in result.payload.items():
        param_meta = param_data.get("metadata", {})
        param_name = param_meta.get("parameter_name", param_id)
        value = param_data.get("value", "")
        
        # Try to parse JSON value for better display
        if value:
            try:
                value_json = json.loads(value)
                if isinstance(value_json, dict):
                    answer = value_json.get("答案", "")[:100]
                    sources = value_json.get("原文出处", [])
                    lines.append(f"  [{param_id}] {param_name}")
                    lines.append(f"    答案: {answer}...")
                    if sources:
                        lines.append(f"    原文出处: {', '.join(str(s) for s in sources[:3])}")
                else:
                    lines.append(f"  [{param_id}] {param_name}: {str(value)[:100]}...")
            except (json.JSONDecodeError, ValueError):
                lines.append(f"  [{param_id}] {param_name}: {str(value)[:100]}...")
        else:
            lines.append(f"  [{param_id}] {param_name}: (empty)")
        lines.append("")
    
    lines.append("=" * 80)
    
    # Save to file
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        
        logger.info(f"Result summary saved to: {file_path}")
        return file_path
        
    except Exception as e:
        logger.error(f"Failed to save result summary to {file_path}: {e}", exc_info=True)
        raise IOError(f"Failed to save summary file: {e}") from e

