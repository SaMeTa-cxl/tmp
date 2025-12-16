"""
Tests for core pipeline abstractions.
"""

from __future__ import annotations

import pytest

from pcb_pipeline.core.context import ExecutionContext
from pcb_pipeline.core.node import Node
from pcb_pipeline.core.component import Component
from pcb_pipeline.core.pipeline import Pipeline, PipelineResult


class TestNode(Node):
    """Test node implementation."""

    async def run(self, context: ExecutionContext) -> ExecutionContext:
        context.payload["test"] = "executed"
        return context


class TestCore:
    """Test core pipeline abstractions."""

    def test_execution_context_update(self, sample_context):
        """Test ExecutionContext update method."""
        updated = sample_context.update(new_key="new_value")
        assert updated.payload["new_key"] == "new_value"
        assert updated.payload["query"] == "test query"  # Original preserved
        assert updated.metadata == sample_context.metadata  # Metadata preserved

    @pytest.mark.asyncio
    async def test_node_execution(self, sample_context):
        """Test node execution."""
        node = TestNode(name="test_node")
        result = await node.run(sample_context)
        assert result.payload["test"] == "executed"

    @pytest.mark.asyncio
    async def test_component_execution(self, sample_context):
        """Test component execution."""
        node1 = TestNode(name="node1")
        node2 = TestNode(name="node2")
        component = Component.from_nodes(name="test_component", nodes=[node1, node2])
        result = await component.execute(sample_context)
        assert result.payload["test"] == "executed"

    @pytest.mark.asyncio
    async def test_pipeline_execution(self, sample_context):
        """Test pipeline execution."""
        node = TestNode(name="test_node")
        component = Component.from_nodes(name="test_component", nodes=[node])
        pipeline = Pipeline.from_components(name="test_pipeline", components=[component])
        result = await pipeline.run(sample_context)
        assert isinstance(result, PipelineResult)
        assert result.output["test"] == "executed"
        assert "test_component" in result.executed_components

