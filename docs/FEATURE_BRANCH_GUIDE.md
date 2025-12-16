# Feature 分支创建和 Pull Request 指南

本文档提供创建 feature 分支、提交代码和发起 Pull Request 的完整流程。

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

3. **确保已配置远程仓库**
   ```bash
   git remote -v
   ```

## 完整流程

### 步骤 1: 检查当前状态

```bash
# 查看当前分支和修改状态
git status

# 查看修改的文件
git diff
```

### 步骤 2: 切换到主分支并拉取最新代码

```bash
# 切换到 master 分支
git checkout master

# 拉取最新代码
git pull origin master
```

### 步骤 3: 创建 feature 分支

```bash
# 创建并切换到新的 feature 分支
# 分支命名规范: feature/功能描述
# 例如: feature/add-api-diagnosis, feature/fix-chroma-metadata
FEATURE_BRANCH_NAME="feature/your-feature-name"
git checkout -b $FEATURE_BRANCH_NAME
```

**分支命名建议：**
- `feature/功能名称` - 新功能
- `bugfix/问题描述` - Bug 修复
- `refactor/重构内容` - 代码重构
- `docs/文档更新` - 文档更新

### 步骤 4: 添加修改的文件

```bash
# 添加所有修改的文件
git add .

# 或者只添加特定文件/目录
git add main.py
git add pcb_pipeline/
git add tests/
git add scripts/
git add docs/
```

**注意：**
- 使用 `git status` 检查要提交的文件
- 确保不要提交敏感信息（如 `config.yaml` 中的密钥）
- 确保不要提交临时文件、日志文件等（检查 `.gitignore`）

### 步骤 5: 提交代码

```bash
# 提交代码，使用清晰的提交信息
git commit -m "feat: 添加新功能或修复问题

- 功能描述1
- 功能描述2
- 修复的问题描述"
```

**提交信息规范（Conventional Commits）：**
- `feat`: 新功能
- `fix`: Bug 修复
- `docs`: 文档更新
- `style`: 代码格式调整
- `refactor`: 代码重构
- `test`: 测试相关
- `chore`: 构建/工具相关

**提交信息格式：**
```
<type>(<scope>): <subject>

<body>

<footer>
```

**示例：**
```
feat(api): add server connection diagnosis

- Add check_api_server.py script for connection testing
- Enhance test_api_manual.py with connection check
- Add detailed error messages and URL display

Closes #123
```

### 步骤 6: 推送分支到远程

```bash
# 推送分支到远程仓库（首次推送）
git push -u origin $FEATURE_BRANCH_NAME

# 后续更新（如果已有远程分支）
git push
```

### 步骤 7: 创建 Pull Request

#### 方式 1: 通过 Web 界面创建（推荐）

1. **访问代码仓库**
   - GitHub: `https://github.com/your-org/pcb-llm`
   - GitLab: `https://gitlab.com/your-org/pcb-llm`
   - CodeArts: 登录华为云 CodeArts 平台

2. **创建合并请求**
   - 通常会看到提示 "Compare & pull request" 或 "创建合并请求"
   - 点击进入 PR 创建页面

3. **填写 PR 信息**
   - **标题**: 简洁描述你的更改（例如：`feat: 添加 API 服务器连接诊断功能`）
   - **描述**: 使用下面的模板填写详细信息
   - **源分支**: `feature/your-feature-name`
   - **目标分支**: `master` (或 `dev`)
   - **评审人**: 选择代码评审人员
   - **关联工作项**: 如果使用 CodeArts，关联相关的工作项

4. **提交合并请求**

#### 方式 2: 使用 GitHub CLI

```bash
# 安装 GitHub CLI: https://cli.github.com/
gh pr create \
  --title "feat: 添加新功能或修复问题" \
  --body "详细描述你的更改内容" \
  --base master \
  --head $FEATURE_BRANCH_NAME
```

#### 方式 3: 使用 CodeArts CLI

```bash
# 需要先安装 CodeArts CLI 并配置认证
# 具体命令请参考 CodeArts 文档
```

## Pull Request 描述模板

```markdown
## 变更类型
- [ ] 新功能 (feature)
- [ ] Bug 修复 (bugfix)
- [ ] 文档更新 (docs)
- [ ] 代码重构 (refactor)
- [ ] 性能优化 (perf)
- [ ] 测试相关 (test)
- [ ] 其他 (chore)

## 变更说明
简要描述本次变更的内容和目的。

## 变更范围
列出本次变更涉及的主要文件和模块：
- `scripts/check_api_server.py`: 新增 API 服务器连接诊断脚本
- `tests/test_api_manual.py`: 增强连接检查和错误提示
- `docs/FEATURE_BRANCH_GUIDE.md`: 新增 feature 分支创建指南

## 测试情况
- [x] 已通过单元测试
- [x] 已通过集成测试
- [x] 已进行手动测试
- [x] 测试结果：通过

## 相关 Issue/工作项
关联的相关 Issue 或工作项编号（如果有）
例如：Closes #123, Related to #456

## 检查清单
- [x] 代码已通过 lint 检查
- [x] 已更新相关文档
- [x] 已添加/更新测试用例
- [x] 提交信息遵循项目规范
- [x] 已检查是否有破坏性变更
```

## 快速命令序列

```bash
# 1. 切换到 master 并拉取最新代码
git checkout master
git pull origin master

# 2. 创建 feature 分支
git checkout -b feature/your-feature-name

# 3. 添加并提交代码
git add .
git commit -m "feat: 你的提交信息"

# 4. 推送到远程
git push -u origin feature/your-feature-name

# 5. 在 Web 界面创建 Pull Request
```

## 常见问题

### 问题 1: 推送被拒绝

如果遇到推送被拒绝，可能是因为远程分支已存在：

```bash
# 先拉取远程分支
git pull origin $FEATURE_BRANCH_NAME --rebase

# 然后再推送
git push
```

### 问题 2: 需要更新 feature 分支

如果 master 分支有新的提交，需要更新你的 feature 分支：

```bash
# 切换到 master 并拉取最新代码
git checkout master
git pull origin master

# 切换回 feature 分支
git checkout $FEATURE_BRANCH_NAME

# 合并 master 的更改
git merge master

# 或者使用 rebase（推荐，保持提交历史整洁）
git rebase master
```

### 问题 3: 提交了错误的文件

如果提交了不应该提交的文件：

```bash
# 撤销最后一次提交（保留文件修改）
git reset --soft HEAD~1

# 重新添加文件
git add <正确的文件>

# 重新提交
git commit -m "feat: 正确的提交信息"
```

### 问题 4: 修改提交信息

```bash
# 修改最后一次提交信息
git commit --amend -m "feat: 新的提交信息"

# 如果已经推送，需要强制推送（谨慎使用）
git push --force-with-lease
```

## 最佳实践

1. **保持分支小而专注**: 每个 feature 分支只包含一个功能或修复
2. **频繁提交**: 将大的更改拆分为多个小的提交
3. **清晰的提交信息**: 使用规范的提交信息格式
4. **及时更新**: 定期从 master 分支拉取最新代码
5. **代码审查**: 确保 PR 通过代码审查后再合并
6. **测试通过**: 确保所有测试通过后再提交 PR

## 参考脚本

项目提供了两个脚本文件，包含完整的命令序列：

- **Linux/Mac**: `scripts/create_feature_branch_and_pr.sh`
- **Windows**: `scripts/create_feature_branch_and_pr.bat`

这些脚本不会自动执行，仅提供命令参考。请根据实际情况修改分支名称和提交信息。

