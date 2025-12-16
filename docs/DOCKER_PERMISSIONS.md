# Docker 挂载目录权限问题解决方案

## 问题描述

当使用非 root 用户（appuser，UID 1000）运行容器时，如果挂载的宿主机目录权限不匹配，会出现权限错误，导致应用无法写入挂载的目录。

## 解决方案

我们已经实现了自动权限修复机制：

### 1. Entrypoint 脚本

`docker-entrypoint.sh` 脚本会在容器启动时：
- 检测是否以 root 用户运行
- 自动修复挂载目录的权限（storage、logs、results）
- 切换到 appuser 用户执行应用

### 2. 工作原理

```
容器启动 (root) 
  → Entrypoint 脚本修复权限
  → 切换到 appuser (UID 1000)
  → 执行应用命令
```

## 使用方法

### 方法 1：使用 docker-run.sh（推荐）

```bash
./docker-run.sh
```

脚本会自动处理权限问题。

### 方法 2：手动运行

```bash
docker run -d \
  --name pcb-llm \
  -p 8000:8000 \
  -v $(pwd)/storage:/app/storage \
  -v $(pwd)/logs:/app/logs \
  -v $(pwd)/results:/app/results \
  -v $(pwd)/config.yaml:/app/config.yaml:ro \
  pcb-llm:latest
```

Entrypoint 脚本会自动修复权限。

### 方法 3：预先设置宿主机权限（可选）

如果你想在宿主机上预先设置权限：

```bash
# Linux/Mac
sudo chown -R 1000:1000 storage logs results
sudo chmod -R 755 storage logs results

# Windows (PowerShell as Administrator)
# 注意：Windows 的权限系统不同，通常不需要手动设置
```

## 验证权限

### 检查容器内权限

```bash
# 进入容器
docker exec -it pcb-llm bash

# 检查用户
id
# 应该显示: uid=1000(appuser) gid=1000(appuser)

# 检查目录权限
ls -la /app/storage
ls -la /app/logs
ls -la /app/results

# 测试写入权限
touch /app/storage/test.txt
touch /app/logs/test.log
touch /app/results/test.json
```

### 检查宿主机权限

```bash
# Linux/Mac
ls -la storage/
ls -la logs/
ls -la results/

# 应该看到文件属于 UID 1000 的用户
```

## 故障排除

### 问题 1：仍然无法写入

**症状**：应用报错 "Permission denied"

**解决方案**：
1. 检查 entrypoint 脚本是否执行：
   ```bash
   docker logs pcb-llm | grep "Fixing permissions"
   ```

2. 手动修复权限（在容器内）：
   ```bash
   docker exec -u root pcb-llm chown -R appuser:appuser /app/storage /app/logs /app/results
   ```

3. 检查挂载点是否正确：
   ```bash
   docker inspect pcb-llm | grep -A 10 Mounts
   ```

### 问题 2：SELinux 限制（Linux）

**症状**：即使权限正确，仍然无法写入

**解决方案**：
```bash
# 添加 :z 或 :Z 标志到挂载卷
docker run -v $(pwd)/storage:/app/storage:z ...
```

### 问题 3：Windows 权限问题

**症状**：Windows 上挂载的目录无法写入

**解决方案**：
- Windows 使用不同的权限系统
- 确保 Docker Desktop 有访问该目录的权限
- 在 Docker Desktop 设置中配置文件共享

## 安全考虑

### 为什么使用 gosu 而不是 su？

- `gosu` 是专门为 Docker 设计的，更轻量
- 不会创建额外的进程
- 更好地处理信号传递

### 为什么不在 Dockerfile 中设置 USER？

- 挂载的卷会覆盖容器内的权限设置
- Entrypoint 脚本可以在运行时动态修复权限
- 更灵活，适应不同的宿主机环境

## 高级配置

### 自定义 UID/GID

如果需要使用不同的 UID/GID：

1. 修改 Dockerfile：
   ```dockerfile
   RUN useradd -m -u YOUR_UID -g YOUR_GID appuser
   ```

2. 修改 entrypoint 脚本中的 chown 命令

### 只读挂载

对于只读挂载（如 config.yaml），不需要修复权限：
```bash
-v $(pwd)/config.yaml:/app/config.yaml:ro
```

## 总结

通过 entrypoint 脚本自动修复权限是最佳实践：
- ✅ 自动处理权限问题
- ✅ 不需要手动干预
- ✅ 适应不同的宿主机环境
- ✅ 保持安全性（最终以非 root 用户运行）

