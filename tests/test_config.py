"""
Tests for configuration management.
"""

from __future__ import annotations

import os
import pytest
from pathlib import Path

from pcb_pipeline.utils.config import PipelineConfig, get_config, set_config


class TestPipelineConfig:
    """Test PipelineConfig."""

    def test_default_config(self):
        """Test default configuration values."""
        config = PipelineConfig()
        assert config.openai_model == "gpt-4o-mini"
        assert config.chroma_collection_name == "pcb_docs"
        assert config.chunk_size == 500

    def test_from_env(self, monkeypatch):
        """Test loading configuration from environment."""
        monkeypatch.setenv("OPENAI_MODEL", "gpt-4")
        monkeypatch.setenv("CHUNK_SIZE", "1000")
        config = PipelineConfig.from_env()
        assert config.openai_model == "gpt-4"
        assert config.chunk_size == 1000

    def test_get_set_config(self):
        """Test global config getter/setter."""
        original_config = get_config()
        new_config = PipelineConfig(openai_model="gpt-4")
        set_config(new_config)
        assert get_config().openai_model == "gpt-4"
        # Restore original
        set_config(original_config)

