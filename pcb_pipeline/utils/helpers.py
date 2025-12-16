"""
Helper functions for PCB pipeline.

Provides common utility functions used across the codebase.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any, Dict, Optional


def ensure_directory(path: Path | str) -> Path:
    """
    Ensure a directory exists, creating it if necessary.

    Args:
        path: Directory path.

    Returns:
        Path object for the directory.
    """
    dir_path = Path(path)
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path


def safe_read_file(file_path: Path | str, encoding: str = "utf-8") -> Optional[str]:
    """
    Safely read a file, returning None if it doesn't exist.

    Args:
        file_path: Path to the file.
        encoding: File encoding. Defaults to utf-8.

    Returns:
        File contents as string, or None if file doesn't exist.
    """
    try:
        return Path(file_path).read_text(encoding=encoding)
    except FileNotFoundError:
        return None


def hash_string(text: str) -> str:
    """
    Generate a SHA256 hash of a string.

    Args:
        text: String to hash.

    Returns:
        Hexadecimal hash string.
    """
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate text to a maximum length.

    Args:
        text: Text to truncate.
        max_length: Maximum length.
        suffix: Suffix to append if truncated.

    Returns:
        Truncated text.
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def merge_dicts(*dicts: Dict[str, Any]) -> Dict[str, Any]:
    """
    Merge multiple dictionaries, with later dicts taking precedence.

    Args:
        *dicts: Dictionaries to merge.

    Returns:
        Merged dictionary.
    """
    result: Dict[str, Any] = {}
    for d in dicts:
        result.update(d)
    return result


def format_duration(seconds: float) -> str:
    """
    Format a duration in seconds to a human-readable string.

    Args:
        seconds: Duration in seconds.

    Returns:
        Formatted duration string (e.g., "1.5s", "2m 30s").
    """
    if seconds < 1:
        return f"{seconds * 1000:.0f}ms"
    if seconds < 60:
        return f"{seconds:.2f}s"
    minutes = int(seconds // 60)
    secs = seconds % 60
    if minutes < 60:
        return f"{minutes}m {secs:.1f}s"
    hours = minutes // 60
    mins = minutes % 60
    return f"{hours}h {mins}m {secs:.1f}s"

