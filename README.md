# PCB-LLM

PCB-LLM 是一个基于大语言模型的 PCB（印刷电路板）参数提取系统，通过 FastAPI 提供 RESTful API 服务。系统采用四阶段处理流程，能够从 Markdown 文档中自动提取 64 种 PCB 参数，支持异步任务处理和增量结果返回。

## 目录

- [功能特性](#功能特性)
- [系统架构](#系统架构)
- [快速开始](#快速开始)
- [API 接口](#api-接口)
- [配置说明](#配置说明)
- [使用示例](#使用示例)
- [开发指南](#开发指南)
- [测试](#测试)
- [项目结构](#项目结构)
- [贡献指南](#贡献指南)

## 功能特性

### 核心功能

- **64 种 PCB 参数提取**：支持从订单信息、结构参数、尺寸规格、布线参数、孔位信息、材料要求、质量指标、电气测试等多个维度提取参数
- **四阶段处理流程**：
  1. **知识库构建**：将 Markdown 文档切分并构建向量索引
  2. **混合检索**：结合 BM25 关键词检索和 Chroma 向量语义检索
  3. **信息压缩**：使用参数特定的提示词对检索结果进行推理和压缩
  4. **格式转换**：将压缩结果转换为标准 JSON 格式
- **异步任务处理**：支持长时间运行的任务，立即返回任务 ID，后台执行
- **增量结果返回**：任务执行过程中可查询部分完成的结果
- **MinIO 集成**：支持从 MinIO 对象存储下载文件进行处理
- **MLflow 跟踪**：可选集成 MLflow 进行实验跟踪和结果记录

### 技术特性

- **混合检索策略**：BM25 关键词检索 + Chroma 向量语义检索 + 重排序
- **参数特定提示词**：每个参数拥有独立的压缩和格式转换提示词模板
- **并行处理**：支持多参数并行提取，最大并发数可配置（最高 64）
- **智能分块**：基于 Qwen3 分词器的 Token 级别文档切分，支持最小块大小合并策略
- **结果持久化**：自动保存详细 JSON 结果和人类可读摘要到文件

## 系统架构

### 架构层次

系统采用三层抽象架构：`Pipeline -> Component -> Node`

- **Pipeline（流水线）**：编排多个阶段，实现完整的业务工作流
- **Component（组件）**：组合相关节点，实现特定的业务功能
- **Node（节点）**：原子任务单元，执行具体的处理操作

### 四阶段处理流程

```
┌─────────────────────────────────────────────────────────┐
│  阶段 1: 知识库构建 (Knowledge Base Construction)        │
│  - Markdown 文档加载                                     │
│  - 文档切分（基于 Token 计数）                           │
│  - 向量化并存储到 Chroma                                 │
└─────────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────────┐
│  阶段 2: 混合检索 (Hybrid Retrieval)                    │
│  - BM25 关键词检索（使用参数特定关键词）                 │
│  - Chroma 向量语义检索                                   │
│  - 结果重排序（可选）                                     │
│  - 结果去重和合并                                         │
└─────────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────────┐
│  阶段 3: 信息压缩 (Compression)                          │
│  - 使用参数特定的压缩提示词                               │
│  - LLM 推理和源文档引用                                  │
│  - 生成推理文本和原文出处                                 │
└─────────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────────┐
│  阶段 4: 格式转换 (Format Conversion)                    │
│  - 使用参数特定的格式提示词                               │
│  - 转换为标准 JSON 格式                                  │
│  - 输出：{"答案": "...", "原文出处": [...]}              │
└─────────────────────────────────────────────────────────┘
```

### 参数系统

每个 PCB 参数包含：

- **参数定义**（`ParameterSpec`）：
  - 参数 ID、名称（中英文）、描述
  - 压缩提示词路径、格式提示词路径
  - 别名、标签、关键词
  - 预定义查询列表（可选）
  - 组件工厂函数

- **提示词模板**：
  - `{parameter_id}.md`：压缩阶段提示词，专注于推理过程和源文档引用
  - `{parameter_id}_format.md`：格式转换阶段提示词，定义输出格式约束

## 快速开始

### 环境要求

- Python 3.8+
- 已安装 Qwen3-32B 分词器（用于 Token 计数）

### 安装步骤

1. **克隆项目并进入目录**

```bash
cd pcb-llm
```

2. **创建虚拟环境（推荐）**

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. **安装依赖**

```bash
pip install -r requirements.txt
```

4. **配置环境**

```bash
# 复制配置模板
cp config.yaml.example config.yaml

# 编辑 config.yaml，设置必要的配置项
# 至少需要配置：
# - OpenAI API 配置（或兼容的 API）
# - Embedding API 配置
# - MinIO 配置（如果使用 MinIO）
# - 分词器路径（tokenizer_local_path）
```

5. **设置环境变量（可选）**

环境变量会覆盖 `config.yaml` 中的配置：

```bash
# Windows PowerShell
$env:OPENAI_API_KEY="your_api_key"
$env:EMBEDDING_API_KEY="your_embedding_key"
$env:MINIO_ACCESS_KEY="your_minio_access_key"
$env:MINIO_SECRET_KEY="your_minio_secret_key"

# Linux/Mac
export OPENAI_API_KEY="your_api_key"
export EMBEDDING_API_KEY="your_embedding_key"
export MINIO_ACCESS_KEY="your_minio_access_key"
export MINIO_SECRET_KEY="your_minio_secret_key"
```

6. **下载 Qwen3 分词器（如果未配置本地路径）**

系统需要 Qwen3-32B 分词器进行 Token 计数。如果未在 `config.yaml` 中配置 `tokenizer_local_path`，系统会尝试从 ModelScope 下载。

建议手动下载并配置：

```bash
# 使用 ModelScope 下载到本地
# 下载后配置 config.yaml 中的 tokenizer_local_path: "tokenizer/qwen3"
```

7. **启动服务**

```bash
# 开发模式（自动重载）
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 或使用 VS Code 调试配置
# 选择 "Python: FastAPI (Debug Mode)" 或 "Python: FastAPI (Normal Mode)"
```

8. **访问 API 文档**

打开浏览器访问：`http://localhost:8000/docs` 查看 Swagger UI 交互式文档。

## API 接口

### 基础接口

#### `GET /`

根路径，返回欢迎信息。

**响应示例：**
```json
{
  "message": "Hello from FastAPI!"
}
```

#### `GET /health`

健康检查接口，返回系统状态和可选的执行指标。

**查询参数：**
- `include_metrics` (bool, 可选)：是否包含执行指标，默认 `true`

**响应示例：**
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "checks": {
    "chroma": "ok",
    "minio": "ok"
  },
  "metrics": {
    "total_requests": 100,
    "success_rate": 0.95,
    "avg_execution_time": 12.5
  }
}
```

#### `GET /metrics`

获取执行指标摘要。

**响应示例：**
```json
{
  "total_operations": 1000,
  "success_count": 950,
  "failure_count": 50,
  "total_duration": 12500.0,
  "avg_duration": 12.5
}
```

#### `POST /metrics/reset`

重置所有收集的指标。

**响应示例：**
```json
{
  "message": "Metrics reset successfully"
}
```

### 任务管理接口

#### `POST /pipeline/pcb-extraction`

提交 PCB 参数提取任务。该接口立即返回任务 ID，实际提取在后台异步执行。

**请求体：**
```json
{
  "task_id": "task_001",
  "task_name": "PCB_Design_001",
  "file_list": [
    "test/1.md",
    "test/2.md"
  ],
  "parameter_list": [
    {"name": "Layer"},
    {"name": "Structure"}
  ],
  "all": false
}
```

**字段说明：**
- `task_id` (string, 必需)：外部任务标识符，必须唯一。如果任务状态为 `PENDING` 或 `RUNNING`，将返回错误；如果为 `COMPLETED` 或 `FAILED`，允许覆盖。
- `task_name` (string, 必需)：PCB 任务名称，用于创建唯一的 Chroma 集合。
- `file_list` (array[string], 必需)：文件路径列表。支持 MinIO 路径格式（如 `bucket/object/path` 或 `s3://bucket/object/path`）。
- `parameter_list` (array[object], 可选)：要提取的参数列表。每个对象必须包含 `name` 键，值必须匹配已注册的参数名称。当 `all=true` 时被忽略。
- `all` (bool, 可选)：如果为 `true`，提取所有已注册的参数（64 个）。默认 `false`。

**响应示例：**
```json
{
  "task_id": "task_001",
  "status": "pending",
  "message": "Task created successfully",
  "created_at": 1703123456.789
}
```

#### `GET /tasks/{task_id}`

查询任务状态和进度。

**路径参数：**
- `task_id` (string)：任务 ID

**响应示例：**
```json
{
  "task_id": "task_001",
  "status": "running",
  "progress": 45.5,
  "created_at": 1703123456.789,
  "started_at": 1703123457.123,
  "completed_at": null,
  "duration": null,
  "result": null,
  "error": null,
  "metadata": {
    "task_name": "PCB_Design_001",
    "parameters_processed": 29,
    "total_parameters": 64
  }
}
```

**任务状态：**
- `pending`：任务已创建，等待执行
- `running`：任务正在执行中
- `completed`：任务成功完成
- `failed`：任务执行失败

#### `GET /tasks/{task_id}/result`

获取任务结果。支持增量返回，即使任务仍在运行，也可以获取部分完成的结果。

**路径参数：**
- `task_id` (string)：任务 ID

**响应示例：**
```json
{
  "task_name": "PCB_Design_001",
  "parameters": {
    "Layer": {
      "答案": "8",
      "原文出处": ["文档1第3页", "文档2第5页"]
    },
    "Structure": {
      "答案": "多层板",
      "原文出处": ["文档1第2页"]
    }
  },
  "executed_components": ["retrieval", "compression", "format"],
  "parameters_processed": 2,
  "execution_time": 12.5,
  "metrics": {
    "total_duration": 12500.0,
    "retrieval_time": 3000.0,
    "compression_time": 5000.0,
    "format_time": 4500.0
  }
}
```

## 配置说明

### 配置文件结构

主要配置文件为 `config.yaml`，支持通过环境变量覆盖。完整配置模板见 `config.yaml.example`。

### 主要配置项

#### OpenAI API 配置

```yaml
openai:
  api_key: null  # 通过 OPENAI_API_KEY 环境变量设置
  model: "gpt-4o-mini"
  base_url: null  # 可选：自定义 API 地址（兼容 OpenAI 格式）
  temperature: null  # 可选：生成温度
  max_tokens: null  # 可选：最大 Token 数
```

#### Chroma 向量存储配置

```yaml
chroma:
  persist_directory: "storage/chroma"  # Chroma 数据库存储目录
  collection_name: "pcb_docs"  # 集合名称
  result_key: "chroma_results"  # 结果存储键名
```

#### 文本处理配置

```yaml
text_processing:
  chunk_size: 500  # 文本块大小（Token 数）
  chunk_overlap: 50  # 块重叠大小（Token 数）
  min_chunk_size: 500  # 最小块大小（Token 数），小于此值的块会合并
  tokenizer_local_path: "tokenizer/qwen3"  # Qwen3 分词器本地路径
```

#### 检索配置

```yaml
retrieval:
  bm25:
    top_k: 5  # BM25 检索返回的 top-k 结果数
  embedding:
    base_url: "http://192.168.140.45:9090/v1"  # Embedding API 地址
    api_key: null  # 通过 EMBEDDING_API_KEY 环境变量设置
    model: "Qwen3-Embedding-0.6B"  # Embedding 模型名称
    top_k: null  # 可选：限制 Embedding 检索结果数
  rerank:
    base_url: "http://192.168.140.45:9090/v1"  # 重排序 API 地址
    api_key: null  # 通过 RERANK_API_KEY 环境变量设置
    model: "bge-reranker-v2-m3"  # 重排序模型名称
    top_n: null  # 可选：重排序后返回的 top-n 结果数
```

#### 压缩配置

```yaml
compression:
  max_context: 8  # 最大上下文块数
  system_prompt: "..."  # 系统提示词（使用模型默认，通常不设置）
  default_instructions: "..."  # 默认指令
```

#### 格式转换配置

```yaml
format:
  default_format: "json"  # 默认输出格式（仅支持 json）
  allowed_formats: ["json"]  # 允许的格式列表
```

#### MinIO 配置

```yaml
minio:
  endpoint: "localhost:9000"  # MinIO 服务器地址
  access_key: null  # 通过 MINIO_ACCESS_KEY 环境变量设置
  secret_key: null  # 通过 MINIO_SECRET_KEY 环境变量设置
  secure: false  # 是否使用 HTTPS
```

#### MLflow 配置

```yaml
mlflow:
  enabled: false  # 是否启用 MLflow 跟踪
  tracking_uri: null  # MLflow 跟踪服务器 URI
  experiment_name: "PCB_Extraction"  # 实验名称
  run_name_template: "{task_name}"  # 运行名称模板
```

#### 流水线执行配置

```yaml
pipeline:
  prompt_version: "latest"  # 提示词版本
  skip_knowledge_stage_default: false  # 是否跳过知识库构建阶段
  parallel_processing_default: false  # 是否启用并行处理
  max_parallel_default: 64  # 最大并发参数处理数（1-64）
```

#### 日志配置

```yaml
logging:
  level: "INFO"  # 日志级别：DEBUG, INFO, WARNING, ERROR, CRITICAL
  file: null  # 可选：日志文件路径
  format: "%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s"
  date_format: "%Y-%m-%d %H:%M:%S"
```

## 使用示例

### 示例 1：提取单个参数

```python
import requests

# 提交任务
response = requests.post(
    "http://localhost:8000/pipeline/pcb-extraction",
    json={
        "task_id": "task_001",
        "task_name": "PCB_Design_001",
        "file_list": ["test/1.md"],
        "parameter_list": [{"name": "Layer"}],
        "all": False
    }
)
task_info = response.json()
print(f"任务 ID: {task_info['task_id']}, 状态: {task_info['status']}")

# 查询任务状态
task_id = task_info['task_id']
status_response = requests.get(f"http://localhost:8000/tasks/{task_id}")
print(status_response.json())

# 获取结果（支持增量返回）
result_response = requests.get(f"http://localhost:8000/tasks/{task_id}/result")
result = result_response.json()
print(f"提取的参数: {result['parameters']}")
```

### 示例 2：提取所有参数

```python
import requests

response = requests.post(
    "http://localhost:8000/pipeline/pcb-extraction",
    json={
        "task_id": "task_002",
        "task_name": "PCB_Design_002",
        "file_list": ["test/1.md", "test/2.md"],
        "all": True  # 提取所有 64 个参数
    }
)
task_info = response.json()
print(f"任务已提交: {task_info['task_id']}")
```

### 示例 3：使用命令行工具测试

项目提供了手动测试脚本 `tests/test_api_manual.py`：

```bash
# 提取单个参数
python tests/test_api_manual.py \
    --file-list "test/1.md" \
    --parameter-list "Layer" \
    --task-name "test_001"

# 提取多个参数
python tests/test_api_manual.py \
    --file-list "test/1.md" "test/2.md" \
    --parameter-list "Layer" "Structure" "Board Thickness and Tolerance" \
    --task-name "test_002"

# 提取所有参数
python tests/test_api_manual.py \
    --file-list "test/1.md" \
    --parameter "all" \
    --task-name "test_all"

# 等待任务完成
python tests/test_api_manual.py \
    --file-list "test/1.md" \
    --parameter-list "Layer" \
    --task-name "test_003" \
    --wait
```

## 开发指南

### 添加新参数

要添加新的 PCB 参数，需要完成以下步骤：

1. **创建参数定义文件**

在 `pcb_pipeline/parameters/` 目录下创建新文件，例如 `new_parameter.py`：

```python
from pathlib import Path
from typing import List
from ..core.component import Component
from .base import ParameterComponentBuilder, ParameterContext
from .spec import ParameterSpec

def build_new_parameter_components() -> List[Component]:
    """构建新参数的组件链"""
    context = ParameterContext(
        parameter_id="new_parameter",
        compression_prompt_path=Path("pcb_pipeline/prompts/parameters/new_parameter.md"),
        format_prompt_path=Path("pcb_pipeline/prompts/parameters/new_parameter_format.md"),
    )
    builder = ParameterComponentBuilder(context)
    return builder.build_components()

NEW_PARAMETER_SPEC = ParameterSpec(
    parameter_id="new_parameter",
    name="新参数名称",
    description="参数描述",
    compression_prompt_path=Path("pcb_pipeline/prompts/parameters/new_parameter.md"),
    format_prompt_path=Path("pcb_pipeline/prompts/parameters/new_parameter_format.md"),
    aliases=("别名1", "别名2"),
    tags=("tag1", "tag2"),
    keywords=("关键词1", "关键词2"),
    predefined_query=("预定义查询1", "预定义查询2"),  # 可选
    component_factory=build_new_parameter_components,
)
```

2. **创建提示词模板**

创建压缩提示词文件 `pcb_pipeline/prompts/parameters/new_parameter.md`：

```markdown
请从以下文档中提取新参数的相关信息。

查询：{query}

上下文文档：
{context_block}

请提供你的推理过程，并引用源文档（使用 [1], [2] 等格式）。
```

创建格式提示词文件 `pcb_pipeline/prompts/parameters/new_parameter_format.md`：

```markdown
请将以下推理文本转换为 JSON 格式。

推理文本：
{reasoning_text}

要求：
1. 输出格式为 JSON
2. 必须包含 "答案" 和 "原文出处" 两个键
3. 如果找不到答案，答案字段填写 "无"

示例：
{
  "答案": "具体答案",
  "原文出处": ["文档1第X页", "文档2第Y页"]
}
```

3. **注册参数**

在 `pcb_pipeline/parameters/__init__.py` 中导入并注册：

```python
from .new_parameter import NEW_PARAMETER_SPEC

PARAMETER_SPECS: tuple[ParameterSpec, ...] = (
    # ... 其他参数 ...
    NEW_PARAMETER_SPEC,
)
```

### 代码结构说明

- **`pcb_pipeline/core/`**：核心抽象类（Pipeline、Component、Node、ExecutionContext）
- **`pcb_pipeline/nodes/`**：原子处理节点（文档加载、切分、检索、LLM 调用等）
- **`pcb_pipeline/components/`**：业务组件（知识库、检索、压缩、格式转换）
- **`pcb_pipeline/pipelines/`**：流水线编排（各阶段流水线和主流水线）
- **`pcb_pipeline/parameters/`**：参数定义和注册
- **`pcb_pipeline/prompts/`**：提示词模板管理
- **`pcb_pipeline/utils/`**：工具函数（配置、日志、指标、MinIO 客户端等）

### 调试技巧

1. **查看日志**：日志包含文件名和行号，便于定位问题
2. **使用 VS Code 调试**：配置了 `launch.json`，支持断点调试
3. **检查任务状态**：通过 `/tasks/{task_id}` 接口查看任务详细状态
4. **查看保存的结果**：结果会自动保存到 `results/` 目录，包含完整 JSON 和摘要

## 测试

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试文件
pytest tests/test_api_integration.py

# 运行并生成覆盖率报告
pytest --cov=pcb_pipeline --cov-report=html

# 详细输出
pytest -v -s
```

### 测试结构

- `tests/test_core.py`：核心抽象类测试
- `tests/test_nodes.py`：节点实现测试
- `tests/test_components.py`：组件测试
- `tests/test_api_integration.py`：API 集成测试
- `tests/test_api_manual.py`：手动 API 测试脚本（不使用 pytest）

### 手动测试 API

使用 `tests/test_api_manual.py` 进行手动 API 测试：

```bash
python tests/test_api_manual.py --help  # 查看帮助
```

## 项目结构

```
pcb-llm/
├── main.py                          # FastAPI 应用入口
├── config.yaml                      # 配置文件（需从 config.yaml.example 复制）
├── config.yaml.example             # 配置模板
├── requirements.txt                 # Python 依赖
├── pytest.ini                       # Pytest 配置
├── README.md                        # 本文档
│
├── pcb_pipeline/                    # 核心代码目录
│   ├── __init__.py
│   ├── core/                        # 核心抽象
│   │   ├── __init__.py
│   │   ├── node.py                  # Node 基类
│   │   ├── component.py             # Component 基类
│   │   ├── pipeline.py              # Pipeline 基类
│   │   ├── context.py               # ExecutionContext
│   │   └── exceptions.py            # 自定义异常
│   │
│   ├── nodes/                       # 原子处理节点
│   │   ├── __init__.py
│   │   ├── markdown_loader.py       # Markdown 文档加载
│   │   ├── markdown_splitter.py     # 文档切分（Token 级别）
│   │   ├── chroma_indexer.py        # Chroma 向量索引
│   │   ├── chroma_retriever.py      # Chroma 向量检索
│   │   ├── bm25_retriever.py        # BM25 关键词检索
│   │   ├── llm_node.py              # LLM 调用节点
│   │   ├── parameter_metadata.py    # 参数元数据注入
│   │   └── prompt_loader.py         # 提示词加载
│   │
│   ├── components/                  # 业务组件
│   │   ├── __init__.py
│   │   ├── knowledge_component.py   # 知识库构建组件
│   │   ├── retrieval_component.py   # 混合检索组件
│   │   ├── compression_component.py # 信息压缩组件
│   │   └── format_component.py      # 格式转换组件
│   │
│   ├── pipelines/                   # 流水线编排
│   │   ├── __init__.py
│   │   ├── knowledge_stage_pipeline.py    # 阶段 1：知识库构建
│   │   ├── retrieval_stage_pipeline.py    # 阶段 2：混合检索
│   │   ├── compression_stage_pipeline.py  # 阶段 3：信息压缩
│   │   ├── format_stage_pipeline.py       # 阶段 4：格式转换
│   │   └── main_pipeline.py               # 主流水线编排器
│   │
│   ├── parameters/                  # 参数定义（64 个参数）
│   │   ├── __init__.py              # 参数注册
│   │   ├── spec.py                  # ParameterSpec 定义
│   │   ├── base.py                  # ParameterComponentBuilder
│   │   ├── parameter_definitions.py # 参数元数据定义
│   │   └── *.py                     # 各参数定义文件
│   │
│   ├── prompts/                     # 提示词模板
│   │   ├── __init__.py
│   │   ├── manager.py               # 提示词管理器
│   │   ├── format_conversion_prompt.md
│   │   └── parameters/              # 参数特定提示词（128 个文件）
│   │       ├── *.md                 # 压缩提示词
│   │       └── *_format.md          # 格式提示词
│   │
│   └── utils/                        # 工具函数
│       ├── __init__.py
│       ├── config.py                # 配置管理
│       ├── logging.py               # 日志设置
│       ├── metrics.py               # 指标收集
│       ├── task_manager.py          # 任务管理
│       ├── minio_client.py          # MinIO 客户端
│       ├── embeddings.py            # 自定义 Embedding
│       ├── client_cache.py          # 客户端缓存
│       ├── health.py                # 健康检查
│       ├── helpers.py               # 辅助函数
│       ├── result_saver.py          # 结果保存
│       └── exceptions.py            # 工具异常
│
├── tests/                            # 测试目录
│   ├── __init__.py
│   ├── conftest.py                  # Pytest 配置和 Fixtures
│   ├── test_core.py                 # 核心抽象测试
│   ├── test_nodes.py                # 节点测试
│   ├── test_components.py           # 组件测试
│   ├── test_api_integration.py      # API 集成测试
│   └── test_api_manual.py           # 手动 API 测试脚本
│
├── scripts/                          # 工具脚本
│   ├── check_minio.py               # MinIO 连接检查
│   ├── generate_parameters.py       # 参数生成脚本
│   └── ...
│
├── results/                          # 结果保存目录（自动创建）
│   └── *.json                        # 任务结果 JSON
│   └── *_summary.txt                # 结果摘要
│
├── storage/                          # 存储目录（自动创建）
│   └── chroma/                      # Chroma 数据库
│
├── logs/                             # 日志目录（可选）
│   └── *.log                         # 日志文件
│
└── .vscode/                          # VS Code 配置
    └── launch.json                   # 调试配置
```

## 许可证

[根据实际情况添加许可证信息]

## 联系方式

[根据实际情况添加联系方式]

## 贡献指南

我们欢迎所有形式的贡献！请查看 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详细的贡献指南。

### 快速开始贡献

1. Fork 本项目
2. 创建功能分支：`git checkout -b feature/your-feature-name`
3. 提交更改：`git commit -m "feat: 添加新功能"`
4. 推送分支：`git push origin feature/your-feature-name`
5. 创建 Pull Request

### 代码规范

- 遵循 [PEP 8](https://www.python.org/dev/peps/pep-0008/) Python 代码风格
- 使用 [Black](https://black.readthedocs.io/) 进行代码格式化
- 使用 [isort](https://pycqa.github.io/isort/) 进行导入排序
- 提交消息遵循 [Conventional Commits](https://www.conventionalcommits.org/) 规范

### 开发工具

```bash
# 安装开发依赖
pip install black isort flake8 pre-commit

# 安装 pre-commit hooks（推荐）
pre-commit install

# 格式化代码
black pcb_pipeline/ tests/
isort pcb_pipeline/ tests/

# 代码检查
flake8 pcb_pipeline/ tests/
```

更多详细信息请参阅 [CONTRIBUTING.md](CONTRIBUTING.md) 和 [代码风格指南](docs/CODE_STYLE.md)。

---

**注意**：本文档基于当前代码版本编写，如有更新请及时同步文档内容。
