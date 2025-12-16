#!/bin/bash
# Docker 构建脚本

set -e

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}开始构建 PCB-LLM Docker 镜像...${NC}"

# 检查 Docker 是否安装
if ! command -v docker &> /dev/null; then
    echo -e "${RED}错误: Docker 未安装，请先安装 Docker${NC}"
    exit 1
fi

# 镜像名称和标签
IMAGE_NAME="pcb-llm"
TAG="${1:-latest}"

# 构建镜像
echo -e "${YELLOW}构建镜像: ${IMAGE_NAME}:${TAG}${NC}"
docker build -t "${IMAGE_NAME}:${TAG}" .

if [ $? -eq 0 ]; then
    echo -e "${GREEN}镜像构建成功！${NC}"
    echo -e "${GREEN}镜像名称: ${IMAGE_NAME}:${TAG}${NC}"
    echo ""
    echo "运行镜像:"
    echo "  docker run -d -p 8000:8000 --name pcb-llm-api ${IMAGE_NAME}:${TAG}"
    echo ""
    echo "或使用 docker-compose:"
    echo "  docker-compose up -d"
else
    echo -e "${RED}镜像构建失败！${NC}"
    exit 1
fi

