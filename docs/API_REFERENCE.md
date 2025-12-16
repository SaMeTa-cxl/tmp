# PCB 参数提取 API 接口文档

## 基础信息

- **服务名称**: PCB FastAPI Demo
- **版本**: 0.1.0
- **默认地址**: `http://127.0.0.1:8000`
- **API 文档**: `http://127.0.0.1:8000/docs` (Swagger UI)
- **ReDoc 文档**: `http://127.0.0.1:8000/redoc`

---

## 接口列表

### 1. 根路径

**接口**: `GET /`

**描述**: 简单的根路径测试接口

**请求参数**: 无

**响应示例**:
```json
{
  "message": "Hello from FastAPI!"
}
```

**状态码**: `200 OK`

---

### 2. 健康检查

**接口**: `GET /health`

**描述**: 检查系统健康状态，包括配置检查、存储检查等

**查询参数**:
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| `include_metrics` | boolean | 否 | `true` | 是否包含执行指标 |

**响应示例**:
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "checks": {
    "configuration": "ok",
    "chroma_storage": "ok",
    "prompts_directory": "ok"
  },
  "metrics": {
    "total_executions": 10,
    "success_rate": 0.95,
    "average_execution_time": 12.5
  }
}
```

**状态码**: `200 OK`

---

### 3. 获取执行指标

**接口**: `GET /metrics`

**描述**: 获取系统执行指标摘要，包括执行次数、成功率、平均执行时间等

**请求参数**: 无

**响应示例**:
```json
{
  "total_executions": 100,
  "successful_executions": 95,
  "failed_executions": 5,
  "success_rate": 0.95,
  "average_execution_time": 12.5,
  "min_execution_time": 5.2,
  "max_execution_time": 45.8
}
```

**状态码**: `200 OK`

---

### 4. 重置指标

**接口**: `POST /metrics/reset`

**描述**: 重置所有收集的执行指标

**请求参数**: 无

**响应示例**:
```json
{
  "message": "Metrics reset successfully"
}
```

**状态码**: `200 OK`

---

### 5. 获取实验名称

**接口**: `GET /experiment/name`

**描述**: 获取当前 MLflow 实验名称。实验名称用于 MLflow 跟踪，确定结果保存的实验分组。

**请求参数**: 无

**响应示例**:
```json
{
  "experiment_name": "PCB_Extraction_Qwen32B_1K_v1.0.3",
  "source": "config"
}
```

**响应字段说明**:

| 字段 | 类型 | 说明 |
|------|------|------|
| `experiment_name` | string | 当前使用的 MLflow 实验名称 |
| `source` | string | 配置来源，可能的值：<br>- `"environment"`: 从环境变量 `MLFLOW_EXPERIMENT_NAME` 读取<br>- `"config"`: 从 `config.yaml` 中的 `mlflow.experiment_name` 读取 |

**实验名称优先级**:
1. **环境变量** `MLFLOW_EXPERIMENT_NAME`（最高优先级）
2. **配置文件** `config.yaml` 中的 `mlflow.experiment_name`
3. **默认值** `"PCB_Extraction"`（fallback）

**状态码**: `200 OK`

**使用示例**:
```bash
# 使用 curl
curl http://127.0.0.1:8000/experiment/name

# 使用 Python
import requests
response = requests.get("http://127.0.0.1:8000/experiment/name")
print(response.json())
# 输出: {'experiment_name': 'PCB_Extraction_Qwen32B_1K_v1.0.3', 'source': 'config'}
```

**注意**: 
- 实验名称用于 MLflow 跟踪，确定结果保存到哪个实验
- 修改实验名称后，新的任务结果会保存到新的实验中
- 建议在开始新的实验批次前检查实验名称是否正确

---

### 6. 提交 PCB 参数提取任务 ⭐

**接口**: `POST /pipeline/pcb-extraction`

**描述**: 提交一个 PCB 参数提取任务进行异步处理。接口立即返回任务 ID，实际提取在后台执行。

**请求体** (`application/json`):
```json
{
  "task_id": "string",           // 必填：外部任务标识符，必须唯一
  "task_name": "string",         // 必填：PCB 任务名称
  "file_list": [                 // 必填：文件列表（MinIO 路径）
    "test/1.md",
    "test/2.md"
  ],
  "parameter_list": [            // 条件必填：要提取的参数列表（当 all=false 时必填）
    {
      "name": "Layer"            // 必填：参数名称，必须匹配已注册的参数名称
    },
    {
      "name": "Board Thickness"
    }
  ],
  "all": false                    // 可选：如果为 true，提取所有已注册的参数（64个），此时 parameter_list 被忽略
}
```

**请求参数说明**:

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `task_id` | string | 是 | 外部任务标识符，必须全局唯一。如果任务 ID 已存在且状态为 PENDING 或 RUNNING，将返回 409 错误 |
| `task_name` | string | 是 | PCB 任务名称，用于创建唯一的向量存储集合 |
| `file_list` | array[string] | 是 | MinIO 文件路径列表。格式：`bucket/object/path` 或 `s3://bucket/object/path`。文件将从 MinIO 下载并处理 |
| `parameter_list` | array[object] | 条件必填 | 要提取的参数列表。每个对象必须包含 `name` 字段，且 `name` 必须匹配已注册的参数名称。当 `all=true` 时此字段被忽略 |
| `all` | boolean | 否 | 如果为 `true`，提取所有已注册的参数（64个）。默认 `false`。当 `all=true` 时，`parameter_list` 被忽略 |

**响应示例**:
```json
{
  "task_id": "task_12345",
  "status": "pending",
  "message": "Task submitted successfully. Use /tasks/{task_id} to check status.",
  "created_at": 1704067200.0
}
```

**状态码**:
- `200 OK`: 任务提交成功
- `400 Bad Request`: 请求参数错误（如 file_list 为空、parameter_list 为空且 all=false、参数名称无效等）
- `409 Conflict`: 任务 ID 已存在且状态为 PENDING 或 RUNNING

**错误响应示例**:
```json
{
  "detail": "Invalid parameter names: InvalidParam. Valid parameter names are: Layer, Board Thickness, ..."
}
```

---

### 7. 获取任务状态

**接口**: `GET /tasks/{task_id}`

**描述**: 获取异步任务的状态信息，包括进度、执行时间等

**路径参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `task_id` | string | 是 | 任务标识符 |

**响应示例**:
```json
{
  "task_id": "task_12345",
  "status": "running",           // pending, running, completed, failed
  "progress": 50.0,              // 0-100，任务进度百分比
  "created_at": 1704067200.0,
  "started_at": 1704067201.0,
  "completed_at": null,
  "duration": null,              // 任务持续时间（秒），完成前为 null
  "result": null,                // 任务结果，完成前为 null
  "error": null,                 // 错误信息，失败时不为 null
  "metadata": {                  // 任务元数据
    "task_name": "test_task",
    "file_list": ["test/1.md"],
    "parameter_list": [{"name": "Layer"}],
    "parameter_names": ["Layer"],
    "parameter_ids": ["layers"]
  }
}
```

**状态码**:
- `200 OK`: 成功获取任务状态
- `404 Not Found`: 任务不存在

**任务状态说明**:
- `pending`: 任务已创建，等待执行
- `running`: 任务正在执行中
- `completed`: 任务执行完成
- `failed`: 任务执行失败

---

### 8. 获取任务结果 ⭐

**接口**: `GET /tasks/{task_id}/result`

**描述**: 获取任务的提取结果。支持增量返回，即使任务仍在运行中也可以获取部分结果。

**路径参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `task_id` | string | 是 | 任务标识符 |

**响应示例**:
```json
{
  "task_name": "test_task",
  "parameters": {
    "layers": {
      "value": "{\"答案\": \"4层\", \"原文出处\": [\"文档1\", \"文档2\"]}",
      "retrieval": {
        "query": "提取层数信息",
        "bm25_results": [
          {
            "text": "PCB 层数为 4 层...",
            "metadata": {
              "source_file": "1.md",
              "file_index": 0,
              "task_name": "test_task",
              "task_id": "task_123"
            },
            "score": 0.95
          }
        ],
        "chroma_results": [
          {
            "text": "层数：4层...",
            "metadata": {
              "source_file": "2.md",
              "file_index": 1,
              "task_name": "test_task",
              "task_id": "task_123"
            },
            "score": 0.88
          }
        ],
        "combined_retrieval_results": [
          {
            "text": "PCB 层数为 4 层...",
            "metadata": {
              "source_file": "1.md",
              "file_index": 0,
              "task_name": "test_task",
              "task_id": "task_123"
            },
            "score": 0.95,
            "source": "bm25",
            "sources": ["bm25", "chroma"]
          }
        ],
        "enhanced_query": "提取层数信息",
        "metadata_statistics": {
          "bm25": {
            "total_fragments": 5,
            "source_files": ["1.md", "2.md"],
            "metadata_keys": ["source_file", "file_index", "task_name", "task_id"]
          },
          "chroma": {
            "total_fragments": 3,
            "source_files": ["1.md", "2.md"],
            "metadata_keys": ["source_file", "file_index", "task_name", "task_id"]
          },
          "combined": {
            "total_fragments": 6,
            "source_files": ["1.md", "2.md"],
            "metadata_keys": ["source_file", "file_index", "task_name", "task_id"]
          }
        }
      },
      "compression": {
        "reasoning": "根据文档分析...",
        "raw_response": "..."
      },
      "format": {
        "formatted_output": "{\"答案\": \"4层\", \"原文出处\": [\"文档1\", \"文档2\"]}",
        "llm_response": "...",
        "format_input_text": "...",
        "format_usage": {
          "prompt_tokens": 100,
          "completion_tokens": 50,
          "total_tokens": 150
        },
        "formatted_type": "json"
      },
      "metadata": {
        "parameter_id": "layers",
        "parameter_name": "Layer",
        "tags": ["structure"]
      }
    },
    "board_thickness": {
      "status": "pending",        // 如果任务仍在运行，未处理的参数显示为 pending
      "value": "",
      "retrieval": {},
      "compression": {},
      "format": {},
      "metadata": {
        "parameter_id": "board_thickness",
        "parameter_name": "Board Thickness",
        "tags": ["dimension"]
      }
    }
  },
  "executed_components": [
    "knowledge",
    "retrieval",
    "compression",
    "format_conversion"
  ],
  "parameters_processed": 1,      // 已处理的参数数量
  "execution_time": 12.5,         // 执行时间（秒）
  "metrics": {                    // 执行指标
    "total_executions": 1,
    "success_rate": 1.0,
    "average_execution_time": 12.5
  }
}
```

**参数结果格式说明**:

每个参数的结果包含以下字段：

| 字段 | 类型 | 说明 |
|------|------|------|
| `value` | string | JSON 字符串，包含 `"答案"` 和 `"原文出处"` 两个字段 |
| `retrieval` | object | 检索阶段的详细结果（见下方说明） |
| `compression` | object | 压缩阶段的推理结果，包含 `reasoning` 和 `raw_response` |
| `format` | object | 格式转换阶段的详细结果（见下方说明） |
| `metadata` | object | 参数的元数据信息，包含 `parameter_id`、`parameter_name`、`tags` |
| `status` | string | 参数处理状态（仅当任务仍在运行时出现，值为 `"pending"`） |

**retrieval 字段说明**:

| 字段 | 类型 | 说明 |
|------|------|------|
| `query` | string | 用于检索的查询文本 |
| `bm25_results` | array | BM25 关键词检索结果列表，每个结果包含 `text`、`metadata`、`score` |
| `chroma_results` | array | Chroma 向量语义检索结果列表，每个结果包含 `text`、`metadata`、`score` |
| `combined_retrieval_results` | array | 合并后的检索结果（去重后），每个结果包含 `text`、`metadata`、`score`、`source`、`sources` |
| `enhanced_query` | string | 增强后的查询文本（通常与 `query` 相同） |
| `metadata_statistics` | object | 元数据统计信息，包含 `bm25`、`chroma`、`combined` 三个子对象的统计 |

**检索结果片段格式**:

每个检索结果片段包含：
- `text`: 片段文本内容
- `metadata`: 元数据对象，包含：
  - `source_file`: 源文件名（如 "1.md"）
  - `file_index`: 文件索引
  - `task_name`: 任务名称
  - `task_id`: 任务ID
  - 其他可能的元数据字段
- `score`: 相关性评分（0-1之间）
- `source`: 主要来源（"bm25" 或 "chroma"），仅在 `combined_retrieval_results` 中
- `sources`: 来源列表（可能同时来自多个检索方法），仅在 `combined_retrieval_results` 中

**format 字段说明**:

| 字段 | 类型 | 说明 |
|------|------|------|
| `formatted_output` | string | 格式化后的输出（JSON 字符串） |
| `llm_response` | string | LLM 的原始响应 |
| `format_input_text` | string | 输入到格式转换阶段的文本 |
| `format_usage` | object | LLM 调用统计，包含 `prompt_tokens`、`completion_tokens`、`total_tokens` |
| `formatted_type` | string | 输出格式类型（通常为 "json"） |

**状态码**:
- `200 OK`: 成功获取任务结果（包括部分结果）
- `404 Not Found`: 任务不存在
- `500 Internal Server Error`: 任务执行失败

**注意**: 
- 即使任务仍在运行（`status: "running"`），此接口也会返回已完成的参数结果
- 未处理的参数在 `parameters` 中显示为 `status: "pending"`

---

## 支持的参数列表

以下是所有已注册的参数名称（`parameter_list` 中的 `name` 字段必须使用这些名称，共 64 个）：

**重要提示**: 参数名称必须**严格匹配**（包括大小写、空格和特殊字符），建议从 API 响应或下方列表复制使用。

### 快速查询参数名称

可以通过以下方式获取最新的参数名称列表：

1. **通过 API 查询**: 访问 `http://127.0.0.1:8000/docs` 查看 Swagger 文档
2. **运行脚本**: `python scripts/get_parameter_names.py` 获取完整列表
3. **查看代码**: 查看 `pcb_pipeline/parameters/` 目录下的参数定义文件

### 常用参数示例

以下是一些常用的参数名称（完整列表请运行上述脚本获取）：

- `Layer` - 层数
- `Board Thickness` - 板厚
- `Structure` - 结构
- `Surface Finish` - 表面处理
- `Inner LW/LS (um)` - 内层线宽/线距
- `Outer LW/LS (um)` - 外层线宽/线距
- `Laser via size (um)` - 激光孔尺寸
- `min. Mech drill size (mm)最小机械孔` - 最小机钻孔尺寸
- `unit size (mm)` - 单元尺寸
- `set size (mm)` - 拼版尺寸
- `unit/set` - 每拼单元数
- `Order Quantity` - 订单数量
- `Customer P/N` - 客户料号

**注意**: 
- 参数名称可能包含中英文混合、特殊字符和单位
- 建议在提交请求前先验证参数名称的有效性
- 如果参数名称无效，API 会返回 400 错误，并列出所有有效的参数名称

---

## 完整调用示例

### Python 示例

```python
import requests
import time

BASE_URL = "http://127.0.0.1:8000"

# 1. 提交提取任务（提取指定参数）
payload = {
    "task_id": f"test_task_{int(time.time())}",
    "task_name": "test_extraction",
    "file_list": [
        "test/1.md",
        "test/2.md"
    ],
    "parameter_list": [
        {"name": "Layer"},
        {"name": "Board Thickness"}
    ],
    "all": False  # 提取指定参数
}

# 或者提取所有参数
payload_all = {
    "task_id": f"test_task_all_{int(time.time())}",
    "task_name": "test_extraction_all",
    "file_list": [
        "test/1.md",
        "test/2.md"
    ],
    "all": True  # 提取所有 64 个参数，parameter_list 会被忽略
}

response = requests.post(
    f"{BASE_URL}/pipeline/pcb-extraction",
    json=payload
)
print("提交任务:", response.json())

task_id = response.json()["task_id"]

# 2. 轮询任务状态
while True:
    status_response = requests.get(f"{BASE_URL}/tasks/{task_id}")
    status_data = status_response.json()
    
    print(f"任务状态: {status_data['status']}, 进度: {status_data['progress']}%")
    
    if status_data["status"] in ["completed", "failed"]:
        break
    
    time.sleep(2)

# 3. 获取任务结果
result_response = requests.get(f"{BASE_URL}/tasks/{task_id}/result")
result_data = result_response.json()

print("提取结果:")
for param_id, param_result in result_data["parameters"].items():
    value = param_result.get('value', '')
    if value:
        print(f"  {param_id}: {value}")
    else:
        print(f"  {param_id}: (pending)")
    
    # 查看检索结果的元数据统计
    retrieval = param_result.get('retrieval', {})
    if retrieval:
        metadata_stats = retrieval.get('metadata_statistics', {})
        if metadata_stats:
            print(f"    检索片段数: BM25={metadata_stats.get('bm25', {}).get('total_fragments', 0)}, "
                  f"Chroma={metadata_stats.get('chroma', {}).get('total_fragments', 0)}")
            source_files = metadata_stats.get('combined', {}).get('source_files', [])
            if source_files:
                print(f"    源文件: {', '.join(source_files)}")
```

### cURL 示例

```bash
# 1. 提交任务
curl -X POST "http://127.0.0.1:8000/pipeline/pcb-extraction" \
  -H "Content-Type: application/json" \
  -d '{
    "task_id": "test_123",
    "task_name": "test_task",
    "file_list": ["test/1.md"],
    "parameter_list": [{"name": "Layer"}]
  }'

# 2. 查询任务状态
curl "http://127.0.0.1:8000/tasks/test_123"

# 3. 获取任务结果
curl "http://127.0.0.1:8000/tasks/test_123/result"
```

### JavaScript 示例

```javascript
const BASE_URL = 'http://127.0.0.1:8000';

// 1. 提交任务
async function submitTask() {
  const response = await fetch(`${BASE_URL}/pipeline/pcb-extraction`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      task_id: `test_${Date.now()}`,
      task_name: 'test_task',
      file_list: ['test/1.md'],
      parameter_list: [{ name: 'Layer' }],
    }),
  });
  
  const data = await response.json();
  console.log('任务已提交:', data);
  return data.task_id;
}

// 2. 查询任务状态
async function checkStatus(taskId) {
  const response = await fetch(`${BASE_URL}/tasks/${taskId}`);
  const data = await response.json();
  return data;
}

// 3. 获取结果
async function getResult(taskId) {
  const response = await fetch(`${BASE_URL}/tasks/${taskId}/result`);
  const data = await response.json();
  return data;
}
```

---

## 错误处理

### 常见错误码

| 状态码 | 说明 | 处理建议 |
|--------|------|----------|
| `200` | 成功 | - |
| `400` | 请求参数错误 | 检查请求体格式和参数名称 |
| `404` | 资源不存在 | 检查任务 ID 是否正确 |
| `409` | 任务 ID 冲突 | 使用不同的任务 ID 或等待现有任务完成 |
| `500` | 服务器内部错误 | 查看服务器日志，检查任务状态 |

### 错误响应格式

```json
{
  "detail": "错误描述信息"
}
```

---

## 注意事项

1. **任务 ID 唯一性**: `task_id` 必须全局唯一。如果任务 ID 已存在且状态为 `PENDING` 或 `RUNNING`，将返回 409 错误。已完成或失败的任务可以被覆盖。

2. **异步处理**: 任务提交后立即返回，实际处理在后台进行。使用 `/tasks/{task_id}` 查询状态，使用 `/tasks/{task_id}/result` 获取结果。

3. **增量结果**: `/tasks/{task_id}/result` 支持增量返回，即使任务仍在运行也可以获取已完成的参数结果。

4. **MinIO 路径格式**: 
   - 支持格式：`bucket/object/path` 或 `s3://bucket/object/path`
   - 文件必须存在于 MinIO 中，否则任务会失败

5. **参数名称**: 必须使用已注册的参数名称（见上方参数列表），大小写和空格必须完全匹配。

6. **提取所有参数**: 设置 `all: true` 可以提取所有 64 个已注册的参数，此时 `parameter_list` 字段会被忽略。

7. **超时处理**: 长时间运行的任务建议使用轮询机制，设置合理的超时时间。

8. **检索结果元数据**: 每个检索结果片段都包含完整的元数据信息，包括源文件名（`source_file`），可以用于追踪每个片段来自哪个文件。

---

## 测试工具

项目提供了手动测试脚本：

```bash
# 运行所有测试
python tests/test_api_manual.py

# 循环测试 1-14.md
python tests/test_api_manual.py --loop --parameter-list "Layer" --wait

# 测试特定任务
python tests/test_api_manual.py --task-id "test_123" --parameter-list "Layer"
```

---

## 联系与支持

如有问题，请查看：
- API 文档：`http://127.0.0.1:8000/docs`
- 项目 README：`README.md`
- 架构文档：`docs/ARCHITECTURE_REVIEW.md`

