# Chroma 数据库 Collection 行为说明

## 当前行为

### Collection 命名规则

在 `main.py` 中，每个任务的 Chroma collection 名称基于 `task_name` 生成：

```python
collection_name = f"task_{payload.task_name}"
```

### 数据存储行为

1. **首次提交**：
   - 如果 `task_name` 为 `"1"`，会创建 collection `"task_1"`
   - 文档会被索引到这个 collection 中

2. **相同 task_name 的后续提交**：
   - 如果再次提交 `task_name="1"` 的任务，会**复用** collection `"task_1"`
   - **新文档会追加到现有 collection 中**，不会清空旧数据
   - 这可能导致检索时返回新旧任务的混合数据

3. **不同 task_name 的提交**：
   - 如果提交 `task_name="2"` 的任务，会创建新的 collection `"task_2"`
   - 不同 task_name 的数据是隔离的

### 问题

**数据累积问题**：
- 如果同一个 `task_name` 被多次使用，每次提交都会在同一个 collection 中追加数据
- 检索时可能返回来自不同任务执行的数据，导致结果不准确
- 例如：第一次提交 `task_name="1"` 索引了文件 A，第二次提交 `task_name="1"` 索引了文件 B，检索时会同时返回 A 和 B 的数据

## 改进建议

### 方案 1：使用 task_id 创建唯一 Collection（推荐）

将 collection 名称改为基于 `task_id`，确保每个任务都有独立的 collection：

```python
# 在 main.py 中修改
collection_name = f"task_{task_id}"  # 使用 task_id 而不是 task_name
```

**优点**：
- 每个任务都有独立的 collection
- 不会出现数据混合问题
- 可以保留历史任务的数据用于分析

**缺点**：
- 会产生更多的 collection（每个任务一个）
- 需要定期清理旧 collection

### 方案 2：索引前清空 Collection

在索引新数据前，先删除旧的 collection：

```python
# 在 ChromaIndexer 中修改
vector_store = Chroma(...)
# 删除旧数据（如果存在）
try:
    vector_store.delete_collection()
except:
    pass
vector_store.add_documents(chunks)
```

**优点**：
- 确保每次任务都使用干净的数据
- 可以复用 `task_name` 作为 collection 名称

**缺点**：
- 无法保留历史数据
- 如果任务失败，数据会被清空

### 方案 3：使用 task_id + task_name 组合

结合 `task_id` 和 `task_name` 创建 collection 名称：

```python
collection_name = f"task_{payload.task_name}_{task_id}"
```

**优点**：
- 既保留了 task_name 的语义，又确保了唯一性
- 可以追踪任务历史

**缺点**：
- Collection 名称较长
- 会产生更多 collection

## 当前代码位置

- Collection 命名：`main.py` 第 205 行
- 索引逻辑：`pcb_pipeline/nodes/chroma_indexer.py` 第 64-70 行
- 检索逻辑：`pcb_pipeline/nodes/chroma_retriever.py` 第 81-88 行

## 建议

**推荐使用方案 1**（基于 task_id），因为：
1. 每个任务都有独立的数据空间
2. 不会出现数据污染
3. 可以保留历史数据用于调试和分析
4. 实现简单，只需修改一行代码

