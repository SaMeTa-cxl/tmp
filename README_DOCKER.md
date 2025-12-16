# Docker 快速开始

## 快速构建和运行

### 方式 1: 使用 Docker Compose（最简单）

```bash
# 构建并启动
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止
docker-compose down
```

### 方式 2: 使用 Docker 命令

```bash
# 构建镜像
docker build -t pcb-llm:latest .

# 运行容器
docker run -d \
  --name pcb-llm-api \
  -p 8000:8000 \
  -v $(pwd)/storage:/app/storage \
  -v $(pwd)/logs:/app/logs \
  -v $(pwd)/results:/app/results \
  -v $(pwd)/config.yaml:/app/config.yaml:ro \
  -e OPENAI_API_KEY="your-api-key" \
  pcb-llm:latest
```

### 方式 3: 使用脚本

```bash
# 构建镜像
bash scripts/docker-build.sh

# 运行容器
bash scripts/docker-run.sh
```

## 访问应用

启动后访问：
- API 文档: http://localhost:8000/docs
- 健康检查: http://localhost:8000/health

## 环境变量

可以通过环境变量覆盖配置：

```bash
OPENAI_API_KEY=your-api-key
OPENAI_BASE_URL=https://api.siliconflow.cn/v1
OPENAI_MODEL=deepseek-ai/DeepSeek-V3.1-Terminus
```

详细文档请查看: [docs/DOCKER_GUIDE.md](docs/DOCKER_GUIDE.md)

