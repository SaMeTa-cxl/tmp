@echo off
REM 创建 feature 分支并提交代码的脚本 (Windows 版本)
REM 注意：此脚本不会自动执行，仅提供命令参考

echo ========================================
echo 创建 Feature 分支并提交代码
echo ========================================
echo.

REM 1. 检查当前状态
echo 步骤 1: 检查当前 Git 状态
echo git status
echo.

REM 2. 确保在 master 分支并拉取最新代码
echo 步骤 2: 切换到 master 分支并拉取最新代码
echo git checkout master
echo git pull origin master
echo.

REM 3. 创建 feature 分支
echo 步骤 3: 创建并切换到新的 feature 分支
echo 请修改下面的分支名称为你的实际功能名称
set FEATURE_BRANCH_NAME=feature/your-feature-name
echo set FEATURE_BRANCH_NAME=feature/your-feature-name
echo git checkout -b %FEATURE_BRANCH_NAME%
echo.

REM 4. 添加修改的文件
echo 步骤 4: 添加修改的文件到暂存区
echo 添加所有修改的文件
echo git add .
echo.
echo 或者只添加特定文件
echo git add main.py pcb_pipeline/ tests/ scripts/ docs/
echo.

REM 5. 提交代码
echo 步骤 5: 提交代码
echo 请根据你的修改内容编写合适的提交信息
echo git commit -m "feat: 添加新功能或修复问题"
echo.
echo - 功能描述1
echo - 功能描述2
echo - 修复的问题描述
echo.

REM 6. 推送分支到远程
echo 步骤 6: 推送分支到远程仓库
echo git push -u origin %FEATURE_BRANCH_NAME%
echo.

REM 7. 创建 Pull Request 的说明
echo ========================================
echo 创建 Pull Request (合并请求)
echo ========================================
echo.

echo 方式 1: 通过 Web 界面创建（推荐）
echo 1. 访问你的代码仓库（GitHub/GitLab/CodeArts）
echo 2. 通常会看到提示 "Compare ^& pull request" 或 "创建合并请求"
echo 3. 点击进入 PR 创建页面
echo 4. 填写以下信息：
echo    - 标题: 简洁描述你的更改
echo    - 描述: 详细说明更改内容、原因、测试情况等
echo    - 源分支: %FEATURE_BRANCH_NAME%
echo    - 目标分支: master (或 dev)
echo    - 评审人: 选择代码评审人员
echo 5. 提交合并请求
echo.

echo 方式 2: 使用 GitHub CLI (如果使用 GitHub)
echo 安装 GitHub CLI: https://cli.github.com/
echo gh pr create --title "feat: 添加新功能或修复问题" --body "详细描述你的更改内容" --base master --head %FEATURE_BRANCH_NAME%
echo.

echo 方式 3: 使用 CodeArts CLI (如果使用华为 CodeArts)
echo 需要先安装 CodeArts CLI 并配置认证
echo 具体命令请参考 CodeArts 文档
echo.

echo ========================================
echo Pull Request 描述模板
echo ========================================
echo.
echo ## 变更类型
echo - [ ] 新功能 (feature)
echo - [ ] Bug 修复 (bugfix)
echo - [ ] 文档更新 (docs)
echo - [ ] 代码重构 (refactor)
echo - [ ] 性能优化 (perf)
echo - [ ] 测试相关 (test)
echo - [ ] 其他 (chore)
echo.
echo ## 变更说明
echo 简要描述本次变更的内容和目的。
echo.
echo ## 变更范围
echo 列出本次变更涉及的主要文件和模块：
echo - 文件1: 变更说明
echo - 文件2: 变更说明
echo.
echo ## 测试情况
echo - [ ] 已通过单元测试
echo - [ ] 已通过集成测试
echo - [ ] 已进行手动测试
echo - [ ] 测试结果：通过/失败
echo.
echo ## 相关 Issue/工作项
echo 关联的相关 Issue 或工作项编号（如果有）
echo.
echo ## 检查清单
echo - [ ] 代码已通过 lint 检查
echo - [ ] 已更新相关文档
echo - [ ] 已添加/更新测试用例
echo - [ ] 提交信息遵循项目规范
echo - [ ] 已检查是否有破坏性变更
echo.

echo ========================================
echo 脚本执行完成
echo ========================================
echo.
echo 注意:
echo 1. 请根据实际情况修改分支名称和提交信息
echo 2. 提交前请仔细检查要提交的文件（使用 git status 和 git diff）
echo 3. 确保不要提交敏感信息（如 config.yaml 中的密钥）
echo 4. 遵循项目的代码规范和提交信息规范
echo.

pause

