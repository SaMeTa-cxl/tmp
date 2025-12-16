from __future__ import annotations

import asyncio
import json
from typing import Optional

from ..core.context import ExecutionContext
from ..core.pipeline import Pipeline, PipelineResult
from ..parameters import PARAMETER_SPECS, ParameterSpec
from ..utils.config import get_config
from ..utils.logging import get_logger
from ..utils.metrics import get_metrics_collector
from .compression_stage_pipeline import build_compression_stage_pipeline
from .format_stage_pipeline import build_format_stage_pipeline
from .knowledge_stage_pipeline import build_knowledge_stage_pipeline
from .retrieval_stage_pipeline import build_retrieval_stage_pipeline

logger = get_logger(__name__)


class PCBParameterExtractionPipeline:
    """
    Main pipeline orchestrating the 4-stage PCB parameter extraction workflow:

    1. Knowledge Base Construction: Ingest markdown documents into vector store
    2. Retrieval: Hybrid BM25 + Chroma retrieval per parameter
    3. Compression: Summarize and extract snippets using parameter-specific prompts
    4. Format Conversion: Format results using parameter-specific format prompts

    This pipeline iterates through all registered parameters (currently 3, target 64)
    and executes the retrieval → compression → format stages for each.
    
    Supports both sequential and parallel parameter processing.
    """

    def __init__(
        self,
        parameter_ids: Optional[list[str]] = None,
        skip_knowledge_stage: bool = False,
        parallel_processing: bool = False,
        max_parallel: int = 4,
    ) -> None:
        """
        Args:
            parameter_ids: If provided, only process these parameter IDs. Otherwise, process all.
            skip_knowledge_stage: If True, assume knowledge base already exists and skip stage 1.
            parallel_processing: If True, process parameters in parallel (default: False).
            max_parallel: Maximum number of parameters to process in parallel (default: 4).
        """
        self.parameter_ids = parameter_ids
        self.skip_knowledge_stage = skip_knowledge_stage
        self.parallel_processing = parallel_processing
        self.max_parallel = max_parallel

        # Build stage pipelines (reused across parameters)
        self.knowledge_pipeline = build_knowledge_stage_pipeline()
        self.retrieval_pipeline = build_retrieval_stage_pipeline()

    def _prepare_base_context(self, context: ExecutionContext) -> ExecutionContext:
        """
        Prepare base context with common configuration for all parameters.
        
        Ensures all required configuration is present in the context payload.
        """
        payload = context.payload
        
        # Ensure chroma configuration is present
        chroma_persist_directory = payload.get(
            "chroma_persist_directory",
            payload.get("persist_directory"),
        )
        chroma_collection_name = payload.get(
            "chroma_collection_name",
            payload.get("collection_name", "pcb_docs"),
        )
        
        if not chroma_persist_directory:
            raise ValueError(
                "`chroma_persist_directory` or `persist_directory` is required. "
                "Please provide a valid path for Chroma storage."
            )
        
        # Update context with normalized configuration
        return context.update(
            chroma_persist_directory=chroma_persist_directory,
            chroma_collection_name=chroma_collection_name,
        )

    async def _process_single_parameter(
        self,
        spec: ParameterSpec,
        base_context: ExecutionContext,
    ) -> tuple[str, dict]:
        """
        Process a single parameter through retrieval, compression, and format stages.
        
        Args:
            spec: Parameter specification
            base_context: Base execution context with configuration
            
        Returns:
            Tuple of (parameter_id, result_dict)
        """
        try:
            # Build parameter-specific query
            base_query = base_context.payload.get("query", "")
            query = spec.build_query(base_query)
            logger.debug(f"Processing parameter '{spec.parameter_id}' with query: {query[:100]}...")

            # Check if query comes from predefined_query
            use_predefined_query = spec.predefined_query is not None and len(spec.predefined_query) > 0

            # Stage 2: Retrieval (with parameter context)
            retrieval_ctx = base_context.update(
                query=query,
                parameter_id=spec.parameter_id,
                parameter_name=spec.name,
                parameter_keywords=list(spec.keywords),
                use_predefined_query=use_predefined_query,
            )
            retrieval_result = await self.retrieval_pipeline.run(retrieval_ctx)
            
            # Continue with the updated context from retrieval
            retrieval_ctx = ExecutionContext(
                metadata=retrieval_result.metadata,
                payload=retrieval_result.payload,
            )

            # Stage 3: Compression (with parameter-specific prompt)
            compression_pipeline = build_compression_stage_pipeline(
                parameter_id=spec.parameter_id,
                prompt_version=base_context.payload.get("prompt_version", "latest"),
            )
            compression_ctx = retrieval_ctx.update(parameter_id=spec.parameter_id)
            compression_result = await compression_pipeline.run(compression_ctx)
            
            # Continue with the updated context from compression
            compression_ctx = ExecutionContext(
                metadata=compression_result.metadata,
                payload=compression_result.payload,
            )

            # Stage 4: Format (with parameter-specific format prompt)
            format_pipeline = build_format_stage_pipeline(
                parameter_id=spec.parameter_id,
                prompt_version=base_context.payload.get("prompt_version", "latest"),
            )
            format_ctx = compression_ctx.update(parameter_id=spec.parameter_id)
            format_result = await format_pipeline.run(format_ctx)

            # Collect results from all stages
            # Retrieval stage results
            config = get_config()
            chroma_result_key = config.chroma_result_key
            bm25_results = retrieval_result.payload.get("bm25_results", [])
            chroma_results = retrieval_result.payload.get(chroma_result_key, [])
            
            # Get combined_retrieval_results from compression stage (where it's actually created)
            combined_retrieval_results = compression_result.payload.get("combined_retrieval_results", [])
            
            # Extract metadata from all retrieval results for statistics
            def extract_metadata_info(results: list) -> dict:
                """Extract metadata information from retrieval results."""
                metadata_info = {
                    "total_fragments": len(results),
                    "source_files": set(),
                    "metadata_keys": set(),
                }
                
                for result in results:
                    metadata = result.get("metadata", {})
                    if metadata:
                        # Collect source_file if available
                        if "source_file" in metadata:
                            metadata_info["source_files"].add(metadata["source_file"])
                        # Collect all metadata keys
                        metadata_info["metadata_keys"].update(metadata.keys())
                
                # Convert sets to lists for JSON serialization
                metadata_info["source_files"] = sorted(list(metadata_info["source_files"]))
                metadata_info["metadata_keys"] = sorted(list(metadata_info["metadata_keys"]))
                
                return metadata_info
            
            # Collect metadata statistics
            bm25_metadata_info = extract_metadata_info(bm25_results)
            chroma_metadata_info = extract_metadata_info(chroma_results)
            combined_metadata_info = extract_metadata_info(combined_retrieval_results) if combined_retrieval_results else {}
            
            retrieval_data = {
                "query": query,
                "bm25_results": bm25_results,
                "chroma_results": chroma_results,
                "enhanced_query": retrieval_result.payload.get("enhanced_query", query),
                "metadata_statistics": {
                    "bm25": bm25_metadata_info,
                    "chroma": chroma_metadata_info,
                    "combined": combined_metadata_info,
                },
            }
            
            # Compression stage results (includes combined_retrieval_results)
            compression_data = compression_result.payload.get("compression_result", {})
            if combined_retrieval_results:
                retrieval_data["combined_retrieval_results"] = combined_retrieval_results
            
            # Format stage results
            format_data = {
                "formatted_output": format_result.payload.get("formatted_output", ""),
                "llm_response": format_result.payload.get("llm_response", ""),
                "format_input_text": format_result.payload.get("format_input_text", ""),
                "format_usage": format_result.payload.get("format_usage", {}),
                "formatted_type": format_result.payload.get("formatted_type", "json"),
            }
            
            # Collect all results
            param_result = {
                "value": format_data["formatted_output"],
                "retrieval": retrieval_data,
                "compression": compression_data,
                "format": format_data,
                "metadata": {
                    "parameter_id": spec.parameter_id,
                    "parameter_name": spec.name,
                    "tags": spec.tags,
                },
            }
            
            logger.info(f"Successfully processed parameter '{spec.parameter_id}'")
            return spec.parameter_id, param_result
            
        except Exception as e:
            logger.error(
                f"Error processing parameter '{spec.parameter_id}': {e}",
                exc_info=True,
            )
            # Return error result instead of raising
            error_result = {
                "value": "",
                "retrieval": {},
                "compression": {},
                "format": {},
                "metadata": {
                    "parameter_id": spec.parameter_id,
                    "parameter_name": spec.name,
                    "tags": spec.tags,
                    "error": str(e),
                    "error_type": type(e).__name__,
                },
            }
            return spec.parameter_id, error_result

    async def run(self, context: ExecutionContext) -> PipelineResult:
        """
        Execute the full 4-stage pipeline for all (or selected) parameters.

        The context payload should include:
        - `markdown_text`: For knowledge stage (if not skipped)
        - `persist_directory` or `chroma_persist_directory`: Chroma storage path
        - `collection_name` or `chroma_collection_name`: Chroma collection name
        - `query`: Base query for retrieval (may be augmented per parameter)

        Returns a PipelineResult with:
        - `output`: Dict mapping parameter_id -> extracted value + metadata
        - `executed_components`: List of all component names executed
        - `metadata`: Includes execution metrics and statistics
        """
        import time
        pipeline_start = time.time()
        metrics = get_metrics_collector()
        
        # Prepare base context with normalized configuration
        context = self._prepare_base_context(context)
        
        # Stage 1: Knowledge Base Construction (if needed)
        if not self.skip_knowledge_stage:
            knowledge_result = await self.knowledge_pipeline.run(context)
            context = ExecutionContext(
                metadata=knowledge_result.metadata,
                payload=knowledge_result.payload,
            )
            if not context.payload.get("chroma_persist_directory"):
                raise ValueError(
                    "Knowledge stage failed to create vector store. "
                    "Check `persist_directory` and `markdown_text` in payload."
                )

        # Determine which parameters to process
        specs_to_process = PARAMETER_SPECS
        if self.parameter_ids:
            specs_to_process = [
                spec for spec in PARAMETER_SPECS if spec.parameter_id in self.parameter_ids
            ]
            if not specs_to_process:
                raise ValueError(
                    f"No matching parameters found for IDs: {self.parameter_ids}"
                )

        # Stages 2-4: Per-parameter extraction
        all_results: dict[str, dict] = {}
        
        # Get task_id from context if available for incremental updates
        task_id = context.metadata.get("task_id")
        task_manager = None
        if task_id:
            from ..utils.task_manager import get_task_manager
            task_manager = get_task_manager()
            # Initialize task result structure with pending status for all parameters
            if task_manager.get_task(task_id):
                task_info = task_manager.get_task(task_id)
                task_info.metadata["total_parameters"] = len(specs_to_process)
                # Initialize all parameters as pending
                if task_info.result is None:
                    task_info.result = {
                        "task_name": task_info.metadata.get("task_name", ""),
                        "parameters": {},
                        "executed_components": [],
                        "parameters_processed": 0,
                        "execution_time": 0.0,
                        "metrics": {},
                    }
                # Mark all parameters as pending initially
                for spec in specs_to_process:
                    task_info.result["parameters"][spec.parameter_id] = {
                        "status": "pending",
                        "value": "",
                        "compression": {},
                        "metadata": {
                            "parameter_id": spec.parameter_id,
                            "parameter_name": spec.name,
                            "tags": spec.tags,
                        },
                    }

        if self.parallel_processing and len(specs_to_process) > 1:
            # Parallel processing with semaphore to limit concurrency
            semaphore = asyncio.Semaphore(self.max_parallel)
            
            async def process_with_semaphore(spec: ParameterSpec) -> tuple[str, dict]:
                async with semaphore:
                    param_id, param_result = await self._process_single_parameter(spec, context)
                    # Incrementally update task result
                    if task_manager and task_id:
                        task_manager.update_parameter_result(task_id, param_id, param_result)
                    return param_id, param_result
            
            logger.info(
                f"Processing {len(specs_to_process)} parameters in parallel "
                f"(max {self.max_parallel} concurrent)"
            )
            results = await asyncio.gather(
                *[process_with_semaphore(spec) for spec in specs_to_process],
                return_exceptions=True,
            )
            
            # Process results
            for result in results:
                if isinstance(result, Exception):
                    logger.error(f"Parallel processing error: {result}", exc_info=True)
                    continue
                param_id, param_result = result
                all_results[param_id] = param_result
        else:
            # Sequential processing
            logger.info(f"Processing {len(specs_to_process)} parameters sequentially")
            for spec in specs_to_process:
                param_id, param_result = await self._process_single_parameter(spec, context)
                all_results[param_id] = param_result
                # Incrementally update task result
                if task_manager and task_id:
                    task_manager.update_parameter_result(task_id, param_id, param_result)

        # Collect executed components from individual stage results
        # Note: In parallel mode, we collect from metrics which tracks all executions
        all_executed: list[str] = []
        # Components are tracked by metrics collector, but we can also collect from results
        # For now, we'll use an empty list as components are tracked at the task level
        
        pipeline_duration = time.time() - pipeline_start
        metrics_summary = metrics.get_summary()
        
        logger.info(
            f"Pipeline completed. Processed {len(specs_to_process)} parameters "
            f"in {pipeline_duration:.2f}s. "
            f"Success rate: {metrics_summary.get('success_rate', 0.0):.2%}"
        )

        # Finalize task result if task_id is available
        if task_manager and task_id:
            task_info = task_manager.get_task(task_id)
            if task_info and task_info.result:
                task_info.result["executed_components"] = list(set(all_executed))
                task_info.result["execution_time"] = pipeline_duration
                task_info.result["metrics"] = metrics_summary
        
        # Create final result
        final_result = PipelineResult(
            payload=all_results,
            executed_components=tuple(set(all_executed)),
            metadata={
                "parameters_processed": len(specs_to_process),
                "execution_time": pipeline_duration,
                "parallel_processing": self.parallel_processing,
                "metrics": metrics_summary,
            },
        )
        
        # Send results to MLflow for tracking
        try:
            # Get configuration
            config = get_config()
            
            # Check if MLflow tracking is enabled
            if not config.mlflow_enabled:
                logger.debug("MLflow tracking is disabled in configuration")
            else:
                import mlflow
                from mlflow.entities import SpanType
                
                # Get task_name from context (corresponds to case_name)
                task_name = context.metadata.get("task_name", "unknown_task")
                
                # Get MLflow settings from configuration
                mlflow_tracking_uri = config.mlflow_tracking_uri
                if not mlflow_tracking_uri:
                    logger.warning("MLflow tracking URI is not configured, skipping MLflow tracking")
                else:
                    # Get experiment_name and run_name from configuration
                    experiment_name = config.mlflow_experiment_name
                    # Format run_name using template (replace {task_name} with actual task_name)
                    run_name_template = config.mlflow_run_name_template
                    run_name = run_name_template.format(task_name=task_name)
                    pipeline_tag = config.mlflow_pipeline_tag
                    
                    # Set MLflow tracking URI
                    mlflow.set_tracking_uri(mlflow_tracking_uri)
                    
                    # Set experiment
                    experiment = mlflow.set_experiment(experiment_name)
                    
                    @mlflow.trace(name="send_single_answer", span_type=SpanType.CHAIN)
                    def send_single_answer(spec_name: str, extracted_value: str) -> dict:
                        """Send a single parameter result to MLflow."""
                        return {"spec_name": spec_name, "extracted_value": extracted_value}
                    
                    # Start MLflow run
                    with mlflow.start_run(
                        run_name=run_name,
                        experiment_id=experiment.experiment_id
                    ):
                        # Set tags
                        mlflow.set_tag("pipeline", pipeline_tag)
                        mlflow.set_tag("case_name", task_name)
                        
                        # Extract results from all_results
                        # all_results structure: {parameter_id: {value, metadata: {parameter_name, ...}, ...}}
                        # value is a JSON string with format: {"答案": "...", "原文出处": [...]}
                        results = []
                        for param_id, param_result in all_results.items():
                            # Get parameter_name from metadata
                            param_metadata = param_result.get("metadata", {})
                            parameter_name = param_metadata.get("parameter_name", param_id)
                            
                            # Get extracted value (formatted output) and extract "答案" from JSON
                            value_str = param_result.get("value", "")
                            extracted_answer = ""
                            
                            if value_str:
                                try:
                                    # Try to parse as JSON and extract "答案" field
                                    if isinstance(value_str, str):
                                        value_json = json.loads(value_str)
                                    else:
                                        value_json = value_str
                                    
                                    # Extract "答案" field from JSON
                                    if isinstance(value_json, dict):
                                        extracted_answer = value_json.get("答案", "")
                                    else:
                                        # If not a dict, use the value as-is
                                        extracted_answer = str(value_str)
                                except (json.JSONDecodeError, ValueError, TypeError) as e:
                                    # If JSON parsing fails, log warning and use empty string
                                    logger.warning(
                                        f"Failed to parse value as JSON for parameter '{param_id}': {e}. "
                                        f"Value: {value_str[:100]}..."
                                    )
                                    extracted_answer = ""
                            
                            # Add to results list
                            results.append({
                                "spec_name": parameter_name,
                                "extracted_value": extracted_answer
                            })
                        
                        # Send each result to MLflow
                        for result in results:
                            send_single_answer(result["spec_name"], result["extracted_value"])
                        
                        logger.info(
                            f"MLflow tracking: Sent {len(results)} parameter results to experiment '{experiment_name}', "
                            f"run '{run_name}'"
                        )
                
        except ImportError:
            logger.warning(
                "MLflow is not installed. Install it with 'pip install mlflow' to enable tracking."
            )
        except Exception as e:
            # Don't fail the pipeline if MLflow tracking fails, just log the error
            logger.warning(f"Failed to send results to MLflow: {e}", exc_info=True)
        
        # Save result to file for inspection and validation
        try:
            from ..utils.result_saver import save_pipeline_result, save_result_summary
            
            # Get task_name and task_id from context
            task_name = context.metadata.get("task_name")
            task_id_from_context = context.metadata.get("task_id")
            
            # Save JSON result
            json_file = save_pipeline_result(
                result=final_result,
                task_name=task_name,
                task_id=task_id_from_context,
                output_format="json",
            )
            logger.info(f"Pipeline result saved to JSON file: {json_file}")
            
            # Save human-readable summary
            summary_file = save_result_summary(
                result=final_result,
                task_name=task_name,
            )
            logger.info(f"Pipeline result summary saved to: {summary_file}")
            
        except Exception as e:
            # Don't fail the pipeline if saving fails, just log the error
            logger.warning(f"Failed to save pipeline result to file: {e}", exc_info=True)
        
        return final_result


def build_pcb_parameter_extraction_pipeline(
    parameter_ids: Optional[list[str]] = None,
    skip_knowledge_stage: bool = False,
    parallel_processing: bool = False,
    max_parallel: int = 4,
) -> PCBParameterExtractionPipeline:
    """
    Factory for the main PCB parameter extraction pipeline.

    Args:
        parameter_ids: Optional list of parameter IDs to process. If None, processes all.
        skip_knowledge_stage: If True, skip knowledge base construction (assume it exists).
        parallel_processing: If True, process parameters in parallel (default: False).
        max_parallel: Maximum number of parameters to process concurrently (default: 4).

    Returns:
        Configured PCBParameterExtractionPipeline instance.
    """
    return PCBParameterExtractionPipeline(
        parameter_ids=parameter_ids,
        skip_knowledge_stage=skip_knowledge_stage,
        parallel_processing=parallel_processing,
        max_parallel=max_parallel,
    )


__all__ = ["PCBParameterExtractionPipeline", "build_pcb_parameter_extraction_pipeline"]
