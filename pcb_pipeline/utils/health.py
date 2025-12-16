"""
Health check utilities for PCB pipeline.

Provides health check endpoints and system status monitoring.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional

from .config import get_config
from .logging import get_logger
from .metrics import get_metrics_collector

logger = get_logger(__name__)


@dataclass
class HealthStatus:
    """Health status information for the pipeline system."""

    status: str  # "healthy", "degraded", "unhealthy"
    version: str
    checks: Dict[str, Any]
    metrics: Optional[Dict[str, Any]] = None


def check_chroma_storage(persist_directory: str) -> Dict[str, Any]:
    """
    Check if Chroma storage directory is accessible.
    
    Args:
        persist_directory: Path to Chroma storage directory
        
    Returns:
        Dictionary with check results
    """
    try:
        path = Path(persist_directory)
        if path.exists() and path.is_dir():
            return {
                "status": "healthy",
                "message": f"Chroma storage directory exists: {persist_directory}",
                "writable": path.stat().st_mode & 0o200 != 0,
            }
        elif not path.exists():
            # Directory doesn't exist, but parent might be writable
            parent = path.parent
            if parent.exists() and parent.is_dir():
                return {
                    "status": "healthy",
                    "message": f"Chroma storage directory will be created: {persist_directory}",
                    "writable": parent.stat().st_mode & 0o200 != 0,
                }
        return {
            "status": "degraded",
            "message": f"Chroma storage path issue: {persist_directory}",
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "message": f"Chroma storage check failed: {e}",
            "error": str(e),
        }


def check_configuration() -> Dict[str, Any]:
    """
    Check if configuration is valid.
    
    Returns:
        Dictionary with check results
    """
    try:
        config = get_config()
        issues = []
        
        # Check critical configurations
        if not config.chroma_persist_directory:
            issues.append("chroma_persist_directory not set")
        
        # Check optional but recommended configurations
        if not config.openai_api_key and not config.embedding_api_key:
            issues.append("No API keys configured (OpenAI or Embedding)")
        
        if issues:
            return {
                "status": "degraded",
                "message": "Configuration has some issues",
                "issues": issues,
            }
        
        return {
            "status": "healthy",
            "message": "Configuration is valid",
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "message": f"Configuration check failed: {e}",
            "error": str(e),
        }


def check_prompts_directory() -> Dict[str, Any]:
    """
    Check if prompts directory exists and is accessible.
    
    Returns:
        Dictionary with check results
    """
    try:
        from ..prompts.manager import get_prompt_manager
        
        manager = get_prompt_manager()
        prompts_dir = manager.prompts_base_dir
        
        if prompts_dir.exists() and prompts_dir.is_dir():
            prompt_files = list(prompts_dir.glob("*.md"))
            return {
                "status": "healthy",
                "message": f"Prompts directory exists with {len(prompt_files)} files",
                "path": str(prompts_dir),
                "file_count": len(prompt_files),
            }
        else:
            return {
                "status": "degraded",
                "message": f"Prompts directory not found: {prompts_dir}",
            }
    except Exception as e:
        return {
            "status": "unhealthy",
            "message": f"Prompts directory check failed: {e}",
            "error": str(e),
        }


def get_health_status(include_metrics: bool = True) -> HealthStatus:
    """
    Get overall health status of the pipeline system.
    
    Args:
        include_metrics: Whether to include execution metrics in the response
        
    Returns:
        HealthStatus object with system health information
    """
    checks: Dict[str, Any] = {}
    
    # Configuration check
    checks["configuration"] = check_configuration()
    
    # Chroma storage check
    config = get_config()
    checks["chroma_storage"] = check_chroma_storage(config.chroma_persist_directory)
    
    # Prompts directory check
    checks["prompts"] = check_prompts_directory()
    
    # Determine overall status
    statuses = [check.get("status", "unknown") for check in checks.values()]
    if "unhealthy" in statuses:
        overall_status = "unhealthy"
    elif "degraded" in statuses:
        overall_status = "degraded"
    else:
        overall_status = "healthy"
    
    # Get metrics if requested
    metrics = None
    if include_metrics:
        metrics_collector = get_metrics_collector()
        metrics = metrics_collector.get_summary()
    
    return HealthStatus(
        status=overall_status,
        version="0.1.0",  # TODO: Get from package version
        checks=checks,
        metrics=metrics,
    )

