"""
Tests for utility functions.
"""

from __future__ import annotations

import pytest
from pathlib import Path

from pcb_pipeline.utils.helpers import (
    ensure_directory,
    safe_read_file,
    hash_string,
    truncate_text,
    merge_dicts,
    format_duration,
)


class TestHelpers:
    """Test helper functions."""

    def test_ensure_directory(self, temp_dir):
        """Test directory creation."""
        new_dir = temp_dir / "test" / "nested"
        result = ensure_directory(new_dir)
        assert result.exists()
        assert result.is_dir()

    def test_safe_read_file(self, temp_dir):
        """Test safe file reading."""
        test_file = temp_dir / "test.txt"
        test_file.write_text("test content", encoding="utf-8")
        assert safe_read_file(test_file) == "test content"
        assert safe_read_file(temp_dir / "nonexistent.txt") is None

    def test_hash_string(self):
        """Test string hashing."""
        text = "test string"
        hash1 = hash_string(text)
        hash2 = hash_string(text)
        assert hash1 == hash2
        assert len(hash1) == 64  # SHA256 hex length

    def test_truncate_text(self):
        """Test text truncation."""
        long_text = "a" * 200
        truncated = truncate_text(long_text, max_length=50)
        assert len(truncated) == 50
        assert truncated.endswith("...")

        short_text = "short"
        assert truncate_text(short_text, max_length=50) == short_text

    def test_merge_dicts(self):
        """Test dictionary merging."""
        dict1 = {"a": 1, "b": 2}
        dict2 = {"b": 3, "c": 4}
        result = merge_dicts(dict1, dict2)
        assert result == {"a": 1, "b": 3, "c": 4}

    def test_format_duration(self):
        """Test duration formatting."""
        assert format_duration(0.5) == "500ms"
        assert format_duration(1.5) == "1.50s"
        assert format_duration(65) == "1m 5.0s"
        assert format_duration(3665) == "1h 1m 5.0s"

