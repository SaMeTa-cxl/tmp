# Docker 部署指南

本文档介绍如何使用 Docker 构建和运行 PCB-LLM 应用。

## 前置要求

- Docker Engine 20.10+ 或 Docker Desktop
- Docker Compose 1.29+（可选，用于 docker-compose）

## 快速开始

### 方式 1: 使用 Docker Compose（推荐）

#### 生产环境

```bash
# 构建并启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

#### 开发环境（支持热重载）

```bash
# 使用开发配置启动
docker-compose -f docker-compose.dev.yml up

# 后台运行
docker-compose -f docker-compose.dev.yml up -d
```

### 方式 2: 使用 Docker 命令

#### 构建镜像

```bash
# 构建镜像
docker build -t pcb-llm:latest .

# 查看镜像
docker images | grep pcb-llm
```

#### 运行容器

```bash
# 运行容器
docker run -d \
  --name pcb-llm-api \
  -p 8000:8000 \
  -e OPENAI_API_KEY="your-api-key" \
  -e OPENAI_BASE_URL="https://api.siliconflow.cn/v1" \
  -v $(pwd)/storage:/app/storage \
  -v $(pwd)/logs:/app/logs \
  -v $(pwd)/results:/app/results \
  -v $(pwd)/config.yaml:/app/config.yaml:ro \
  pcb-llm:latest

# 查看日志
docker logs -f pcb-llm-api

# 停止容器
docker stop pcb-llm-api

# 删除容器
docker rm pcb-llm-api
```

## 环境变量配置

可以通过环境变量覆盖 `config.yaml` 中的配置：

### OpenAI API 配置

```bash
OPENAI_API_KEY=your-api-key
OPENAI_BASE_URL=https://api.siliconflow.cn/v1
OPENAI_MODEL=deepseek-ai/DeepSeek-V3.1-Terminus
OPENAI_NO_THINK=true
```

### Chroma 配置

```bash
CHROMA_PERSIST_DIRECTORY=/app/storage/chroma
CHROMA_COLLECTION_NAME=pcb_docs
```

### MinIO 配置

```bash
MINIO_ENDPOINT=10.97.87.11:19000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
MINIO_BUCKET=test
```

### 日志配置

```bash
LOG_LEVEL=INFO
LOG_FILE=/app/logs/app.log
```

## 数据持久化

容器中的数据会通过 volume 挂载到宿主机：

- `./storage` - Chroma 向量数据库
- `./logs` - 应用日志
- `./results` - 提取结果
- `./tokenizer` - 分词器文件（只读）

## 健康检查

容器包含健康检查，可以通过以下方式查看：

```bash
# 查看容器健康状态
docker ps

# 查看健康检查详情
docker inspect --format='{{json .State.Health}}' pcb-llm-api | jq

# 手动检查健康状态
curl http://localhost:8000/health
```

## 访问应用

启动后，可以通过以下地址访问：

- API 文档: http://localhost:8000/docs
- ReDoc 文档: http://localhost:8000/redoc
- 健康检查: http://localhost:8000/health

## 调试

### 进入容器

```bash
# 进入运行中的容器
docker exec -it pcb-llm-api bash

# 以 root 用户进入（如果需要）
docker exec -it --user root pcb-llm-api bash
```

### 查看日志

```bash
# 实时查看日志
docker logs -f pcb-llm-api

# 查看最近 100 行日志
docker logs --tail 100 pcb-llm-api

# 查看带时间戳的日志
docker logs -f -t pcb-llm-api
```

### 重启服务

```bash
# 重启容器
docker restart pcb-llm-api

# 或使用 docker-compose
docker-compose restart
```

## 构建优化

### 多阶段构建

Dockerfile 使用多阶段构建，减小最终镜像大小：

1. **Builder 阶段**: 安装构建依赖和 Python 包
2. **Runtime 阶段**: 只包含运行时需要的文件

### 镜像大小优化

- 使用 `python:3.11-slim` 基础镜像
- 多阶段构建，只复制必要的文件
- 使用 `.dockerignore` 排除不必要的文件
- 清理 apt 缓存和 pip 缓存

## 生产环境建议

### 1. 使用环境变量文件

创建 `.env` 文件：

```bash
OPENAI_API_KEY=your-secure-api-key
OPENAI_BASE_URL=https://api.siliconflow.cn/v1
MINIO_ENDPOINT=your-minio-endpoint
MINIO_ACCESS_KEY=your-access-key
MINIO_SECRET_KEY=your-secret-key
```

然后在 docker-compose.yml 中引用：

```yaml
env_file:
  - .env
```

### 2. 使用 Docker Secrets（Docker Swarm）

对于敏感信息，使用 Docker Secrets：

```bash
echo "your-api-key" | docker secret create openai_api_key -
```

### 3. 资源限制

在 docker-compose.yml 中添加资源限制：

```yaml
deploy:
  resources:
    limits:
      cpus: '2'
      memory: 4G
    reservations:
      cpus: '1'
      memory: 2G
```

### 4. 日志管理

配置日志轮转：

```yaml
logging:
  driver: "json-file"
  options:
    max-size: "10m"
    max-file: "3"
```

## 常见问题

### 问题 1: 端口被占用

```bash
# 检查端口占用
netstat -tuln | grep 8000
# 或
lsof -i :8000

# 修改 docker-compose.yml 中的端口映射
ports:
  - "8001:8000"  # 使用 8001 端口
```

### 问题 2: 权限问题

如果遇到权限问题，检查挂载目录的权限：

```bash
# 修复权限
sudo chown -R 1000:1000 storage logs results
```

### 问题 3: 内存不足

如果容器因内存不足被杀死：

```bash
# 增加内存限制
docker run -m 4g pcb-llm:latest
```

### 问题 4: 网络连接问题

如果无法连接到外部 API：

```bash
# 检查网络连接
docker exec pcb-llm-api curl -v https://api.siliconflow.cn/v1

# 使用 host 网络模式（不推荐，仅用于调试）
docker run --network host pcb-llm:latest
```

## 构建和推送镜像

### 构建镜像

```bash
# 构建
docker build -t pcb-llm:latest .

# 打标签
docker tag pcb-llm:latest your-registry/pcb-llm:v1.0.0
```

### 推送到镜像仓库

```bash
# 登录到镜像仓库
docker login your-registry.com

# 推送镜像
docker push your-registry/pcb-llm:v1.0.0
```

## 清理

```bash
# 停止并删除容器
docker-compose down

# 删除镜像
docker rmi pcb-llm:latest

# 清理未使用的资源
docker system prune -a
```

