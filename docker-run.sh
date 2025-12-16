#!/bin/bash
# Docker run command for PCB-LLM API

# Basic command (minimal)
docker run -d \
  --name pcb-llm \
  -p 9000:8000 \
  -v $(pwd)/storage:/app/storage \
  -v $(pwd)/logs:/app/logs \
  -v $(pwd)/results:/app/results \
  -v $(pwd)/config.yaml:/app/config.yaml:ro \
  --restart unless-stopped \
  pcb-llm:latest

# Full command with environment variables (uncomment to use)
# docker run -d \
#   --name pcb-llm-api \
#   -p 8000:8000 \
#   -e OPENAI_API_KEY="${OPENAI_API_KEY:-your-api-key}" \
#   -e OPENAI_BASE_URL="${OPENAI_BASE_URL:-http://1.95.3.91:9090/v1}" \
#   -e OPENAI_MODEL="${OPENAI_MODEL:-Qwen3-32B-1}" \
#   -e EMBEDDING_API_KEY="${EMBEDDING_API_KEY:-your-embedding-key}" \
#   -e EMBEDDING_BASE_URL="${EMBEDDING_BASE_URL:-http://192.168.140.45:9090/v1}" \
#   -e EMBEDDING_MODEL="${EMBEDDING_MODEL:-Qwen3-Embedding-0.6B}" \
#   -e RERANK_API_KEY="${RERANK_API_KEY:-your-rerank-key}" \
#   -e RERANK_BASE_URL="${RERANK_BASE_URL:-http://192.168.140.45:9090/v1}" \
#   -e RERANK_MODEL="${RERANK_MODEL:-your-rerank-model}" \
#   -e MINIO_ENDPOINT="${MINIO_ENDPOINT:-10.97.87.11:19000}" \
#   -e MINIO_ACCESS_KEY="${MINIO_ACCESS_KEY:-minioadmin}" \
#   -e MINIO_SECRET_KEY="${MINIO_SECRET_KEY:-minioadmin}" \
#   -e MINIO_BUCKET="${MINIO_BUCKET:-test}" \
#   -e MLFLOW_TRACKING_URI="${MLFLOW_TRACKING_URI:-http://192.168.140.45:5000}" \
#   -e MLFLOW_EXPERIMENT_NAME="${MLFLOW_EXPERIMENT_NAME:-PCB_Extraction}" \
#   -e LOG_LEVEL="${LOG_LEVEL:-INFO}" \
#   -v $(pwd)/storage:/app/storage \
#   -v $(pwd)/logs:/app/logs \
#   -v $(pwd)/results:/app/results \
#   -v $(pwd)/config.yaml:/app/config.yaml:ro \
#   --restart unless-stopped \
#   pcb-llm:latest

