# 手动 API 测试脚本使用说明

## 概述

`test_api_manual.py` 是一个独立的 Python 脚本，不使用 pytest，直接通过 HTTP 请求测试 FastAPI API 端点。

## 安装依赖

```bash
pip install requests
```

## 使用方法

### 1. 基本使用（运行所有测试）

```bash
# 使用默认配置（127.0.0.1:8000）
python tests/test_api_manual.py

# 指定服务器地址和端口
python tests/test_api_manual.py --host 127.0.0.1 --port 8000
```

### 2. 等待任务完成

```bash
# 运行测试并等待任务完成（可能需要较长时间）
python tests/test_api_manual.py --wait
```

### 3. 测试特定任务

```bash
# 查询指定任务的状态和结果
python tests/test_api_manual.py --task-id your_task_id

# 等待指定任务完成
python tests/test_api_manual.py --task-id your_task_id --wait
```

### 4. 自定义请求参数

```bash
# 指定文件列表和参数列表
python tests/test_api_manual.py \
    --file-list "bucket/file1.md" "bucket/file2.md" \
    --parameter-list "Layer" "Surface Finish" \
    --task-name "custom_test"
```

## 测试内容

脚本会测试以下端点：

1. **GET /** - 根路径
2. **GET /health** - 健康检查
3. **GET /metrics** - 获取指标
4. **POST /metrics/reset** - 重置指标
5. **POST /pipeline/pcb-extraction** - 创建提取任务
6. **GET /tasks/{task_id}** - 获取任务状态
7. **GET /tasks/{task_id}/result** - 获取任务结果
8. **错误处理测试** - 验证无效请求的正确处理

## 命令行参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--host` | 服务器主机地址 | `127.0.0.1` |
| `--port` | 服务器端口 | `8000` |
| `--wait` | 等待任务完成 | `False` |
| `--task-id` | 指定任务 ID（只测试该任务） | 无 |
| `--task-name` | 任务名称 | `manual_test` |
| `--file-list` | 文件列表（MinIO 路径） | `["test/bucket/sample.md"]` |
| `--parameter-list` | 参数名称列表 | `["Layer"]` |

## 示例输出

```
============================================================
开始 API 测试
============================================================
服务器地址: http://127.0.0.1:8000

============================================================
测试: 根路径 (GET /)
============================================================
状态码: 200
响应: {
  "message": "PCB Parameter Extraction API"
}

✓ 根路径访问成功

============================================================
测试: 健康检查 (GET /health)
============================================================
状态码: 200
响应: {
  "status": "healthy"
}

✓ 健康检查通过

...

============================================================
测试总结
============================================================
root                           ✓ 通过
health                         ✓ 通过
metrics                        ✓ 通过
reset_metrics                  ✓ 通过
invalid_request                ✓ 通过
create_task                    ✓ 通过
get_task_status                ✓ 通过
get_task_result                ✓ 通过
------------------------------------------------------------
总计: 8, 通过: 8, 失败: 0
============================================================

🎉 所有测试通过！
```

## 注意事项

1. **服务器必须运行**：在运行测试脚本之前，确保 FastAPI 服务器正在运行：
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```

2. **任务执行时间**：如果使用 `--wait` 参数，任务可能需要较长时间完成，取决于：
   - 文件数量和大小
   - 参数数量
   - 系统性能

3. **MinIO 路径**：`--file-list` 中的路径应该是 MinIO 路径格式，例如：
   - `bucket/file.md`
   - `s3://bucket/file.md`

4. **参数名称**：`--parameter-list` 中的参数名称必须是已注册的参数名称，例如：
   - `Layer`
   - `Surface Finish`
   - `层数`

## 与 pytest 测试的区别

| 特性 | 手动测试脚本 | pytest 测试 |
|------|-------------|------------|
| 依赖 | 需要运行中的服务器 | 不需要（使用 TestClient） |
| Mock | 不 mock，真实请求 | 使用 mock |
| 速度 | 较慢（真实网络请求） | 较快（内存调用） |
| 用途 | 集成测试、手动验证 | 单元测试、CI/CD |
| 调试 | 容易（直接查看响应） | 需要调试工具 |

## 故障排除

### 连接错误

如果遇到连接错误，检查：
1. 服务器是否正在运行
2. 主机和端口是否正确
3. 防火墙设置

### 任务创建失败

如果任务创建失败，检查：
1. 参数名称是否正确
2. 文件路径格式是否正确
3. MinIO 服务是否可访问

### 任务超时

如果任务长时间不完成：
1. 检查服务器日志
2. 使用 `--task-id` 查询任务状态
3. 检查系统资源使用情况

