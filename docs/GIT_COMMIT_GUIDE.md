# Git 提交指南

本文档提供了将代码提交到全新代码仓库的完整步骤。

## 前置准备

1. **确保已安装 Git**
   ```bash
   git --version
   ```

2. **配置 Git 用户信息**（如果尚未配置）
   ```bash
   git config --global user.name "Your Name"
   git config --global user.email "your.email@example.com"
   ```

## 步骤 1: 初始化 Git 仓库

```bash
# 在项目根目录执行
git init
```

## 步骤 2: 添加所有文件到暂存区

```bash
# 添加所有文件（.gitignore 中排除的文件不会被添加）
git add .

# 或者只添加特定文件
# git add main.py pcb_pipeline/ scripts/ docs/ README.md
```

## 步骤 3: 创建初始提交

```bash
git commit -m "Initial commit: PCB-LLM parameter extraction pipeline

- FastAPI-based REST API for PCB parameter extraction
- Pipeline architecture with components and nodes
- Support for 64 PCB parameters
- Knowledge base ingestion with Chroma vector store
- Hybrid retrieval (BM25 + Chroma)
- Information compression and format conversion
- Asynchronous task processing
- MinIO integration for file storage
- MLflow tracking integration
- Comprehensive test suite
- Complete documentation"
```

## 步骤 4: 添加远程仓库

### 如果使用 GitHub/GitLab/Gitee

```bash
# 替换为你的实际仓库地址
git remote add origin https://github.com/your-username/pcb-llm.git

# 或者使用 SSH
# git remote add origin git@github.com:your-username/pcb-llm.git
```

### 如果使用华为 CodeArts

```bash
# 替换为你的实际仓库地址
git remote add origin https://codearts.cn-north-4.myhuaweicloud.com/your-project/pcb-llm.git
```

## 步骤 5: 推送到远程仓库

```bash
# 推送主分支到远程（首次推送）
git push -u origin main

# 如果默认分支是 master，使用：
# git push -u origin master

# 如果远程仓库已有内容，可能需要先拉取：
# git pull origin main --allow-unrelated-histories
# git push -u origin main
```

## 完整命令序列（一键执行）

```bash
# 1. 初始化仓库
git init

# 2. 添加所有文件
git add .

# 3. 创建初始提交
git commit -m "Initial commit: PCB-LLM parameter extraction pipeline"

# 4. 添加远程仓库（请替换为实际地址）
git remote add origin <YOUR_REPOSITORY_URL>

# 5. 推送到远程
git push -u origin main
```

## 后续提交工作流

### 日常开发提交

```bash
# 1. 查看修改状态
git status

# 2. 添加修改的文件
git add <file1> <file2>
# 或添加所有修改
git add .

# 3. 提交更改
git commit -m "描述你的更改"

# 4. 推送到远程
git push
```

### 创建新分支

```bash
# 创建并切换到新分支
git checkout -b feature/new-feature

# 在新分支上开发并提交
git add .
git commit -m "Add new feature"

# 推送新分支到远程
git push -u origin feature/new-feature
```

## 注意事项

1. **敏感信息**: 确保 `config.yaml` 等包含敏感信息的文件已在 `.gitignore` 中排除
2. **大文件**: 如果仓库中有大文件，考虑使用 Git LFS
3. **提交信息**: 使用清晰、描述性的提交信息，遵循项目的提交规范
4. **分支策略**: 根据团队规范选择合适的分支策略（如 Git Flow）

## 常见问题

### 问题 1: 推送被拒绝

如果遇到 `refusing to merge unrelated histories` 错误：

```bash
git pull origin main --allow-unrelated-histories
git push -u origin main
```

### 问题 2: 需要强制推送（谨慎使用）

```bash
# 仅在确定需要覆盖远程历史时使用
git push -u origin main --force
```

### 问题 3: 查看远程仓库

```bash
# 查看已配置的远程仓库
git remote -v

# 修改远程仓库地址
git remote set-url origin <NEW_URL>
```

## 提交信息规范建议

建议使用以下格式：

```
<type>(<scope>): <subject>

<body>

<footer>
```

示例：

```
feat(api): add support for batch parameter extraction

- Add batch processing endpoint
- Implement parallel parameter extraction
- Add progress tracking for batch jobs

Closes #123
```

类型说明：
- `feat`: 新功能
- `fix`: 修复bug
- `docs`: 文档更新
- `style`: 代码格式调整
- `refactor`: 代码重构
- `test`: 测试相关
- `chore`: 构建/工具相关

