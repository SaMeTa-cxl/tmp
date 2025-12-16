#!/bin/bash
# Docker 运行脚本

set -e

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

IMAGE_NAME="pcb-llm"
CONTAINER_NAME="pcb-llm-api"
PORT="${1:-8000}"

# 检查镜像是否存在
if ! docker images | grep -q "${IMAGE_NAME}"; then
    echo -e "${YELLOW}镜像不存在，开始构建...${NC}"
    ./scripts/docker-build.sh
fi

# 停止并删除已存在的容器
if docker ps -a | grep -q "${CONTAINER_NAME}"; then
    echo -e "${YELLOW}停止并删除已存在的容器...${NC}"
    docker stop "${CONTAINER_NAME}" 2>/dev/null || true
    docker rm "${CONTAINER_NAME}" 2>/dev/null || true
fi

# 创建必要的目录
mkdir -p storage logs results

# 运行容器
echo -e "${GREEN}启动容器: ${CONTAINER_NAME}${NC}"
docker run -d \
    --name "${CONTAINER_NAME}" \
    -p "${PORT}:8000" \
    -v "$(pwd)/storage:/app/storage" \
    -v "$(pwd)/logs:/app/logs" \
    -v "$(pwd)/results:/app/results" \
    -v "$(pwd)/config.yaml:/app/config.yaml:ro" \
    -v "$(pwd)/tokenizer:/app/tokenizer:ro" \
    -e OPENAI_API_KEY="${OPENAI_API_KEY:-sk-wtxbbfuxvrxesrobaqnuqgmyosahhcswqklrwurinhywwuxo}" \
    -e OPENAI_BASE_URL="${OPENAI_BASE_URL:-https://api.siliconflow.cn/v1}" \
    "${IMAGE_NAME}:latest"

if [ $? -eq 0 ]; then
    echo -e "${GREEN}容器启动成功！${NC}"
    echo ""
    echo "查看日志:"
    echo "  docker logs -f ${CONTAINER_NAME}"
    echo ""
    echo "访问 API:"
    echo "  http://localhost:${PORT}/docs"
    echo ""
    echo "停止容器:"
    echo "  docker stop ${CONTAINER_NAME}"
else
    echo -e "${RED}容器启动失败！${NC}"
    exit 1
fi

