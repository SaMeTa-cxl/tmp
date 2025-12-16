# 贡献指南

感谢您对 PCB-LLM 项目的关注！本文档将指导您如何为项目做出贡献。

## 目录

- [行为准则](#行为准则)
- [开始之前](#开始之前)
- [开发流程](#开发流程)
- [代码规范](#代码规范)
- [提交规范](#提交规范)
- [代码审查](#代码审查)
- [测试要求](#测试要求)
- [文档要求](#文档要求)
- [问题报告](#问题报告)
- [功能请求](#功能请求)

## 行为准则

### 我们的承诺

为了营造开放和友好的环境，我们承诺：

- 使用欢迎和包容的语言
- 尊重不同的观点和经验
- 优雅地接受建设性批评
- 专注于对社区最有利的事情
- 对其他社区成员表示同理心

### 不可接受的行为

- 使用性化的语言或图像
- 人身攻击、侮辱性/贬损性评论
- 公开或私下骚扰
- 未经明确许可发布他人的私人信息
- 其他在专业环境中不适当的行为

## 开始之前

### 环境准备

> **注意**：本项目使用华为云 CodeArts 平台进行代码管理。CodeArts 中的术语与 GitHub 略有不同：
> - **工作项**（Issue）：用于问题跟踪和需求管理
> - **合并请求**（Merge Request）：用于代码合并，相当于 GitHub 的 Pull Request
> 
> 详细说明请参阅 [CodeArts 使用指南](docs/CODEARTS_GUIDE.md)

1. **克隆仓库**：
   ```bash
   git clone https://codearts.cn-north-4.huaweicloud.com/your-project/pcb-llm.git
   cd pcb-llm
   ```
   或使用 CodeArts 提供的克隆地址
3. **创建分支**：
   ```bash
   git checkout -b feature/your-feature-name
   # 或
   git checkout -b fix/your-bug-fix
   ```
4. **设置开发环境**：
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # 或
   venv\Scripts\activate  # Windows
   pip install -r requirements.txt
   ```

### 安装开发工具（推荐）

```bash
# 安装代码格式化工具
pip install black isort flake8 mypy

# 安装 pre-commit hooks（可选但推荐）
pip install pre-commit
pre-commit install
```

## 开发流程

### 分支策略

我们采用以下分支命名规范：

- **主分支**：`main` - 生产就绪代码
- **功能分支**：`feature/功能名称` - 新功能开发
- **修复分支**：`fix/问题描述` - Bug 修复
- **文档分支**：`docs/文档内容` - 文档更新
- **重构分支**：`refactor/重构内容` - 代码重构

**示例：**
```bash
feature/add-new-parameter
fix/chroma-retrieval-error
docs/update-api-docs
refactor/simplify-pipeline
```

### 工作流程

1. **从 main 分支创建新分支**
   ```bash
   git checkout main
   git pull origin main
   git checkout -b feature/your-feature-name
   ```

2. **进行开发和测试**
   - 编写代码
   - 添加/更新测试
   - 确保所有测试通过
   - 更新相关文档

3. **提交更改**
   ```bash
   git add .
   git commit -m "feat: 添加新功能描述"
   ```

4. **推送分支**
   ```bash
   git push origin feature/your-feature-name
   ```

5. **创建合并请求**
   - 在 CodeArts 平台上创建合并请求（Merge Request）
   - 填写合并请求模板（参考 `.github/pull_request_template.md`）
   - 选择评审人
   - 关联相关工作项
   - 等待代码审查

6. **根据审查意见修改**
   - 根据审查意见进行修改
   - 推送新的提交（不要创建新的合并请求）
   - 合并请求会自动更新

7. **合并到 main**
   - 所有门禁检查通过
   - 评审通过后，维护者会合并代码
   - 删除功能分支

## 代码规范

### Python 代码风格

我们遵循 [PEP 8](https://www.python.org/dev/peps/pep-0008/) Python 代码风格指南。

#### 基本规则

- **缩进**：使用 4 个空格，不使用 Tab
- **行长度**：每行最多 88 个字符（Black 默认值）
- **导入顺序**：
  1. 标准库导入
  2. 第三方库导入
  3. 本地应用/库导入
- **命名规范**：
  - 类名：`PascalCase`（如 `ParameterSpec`）
  - 函数/变量名：`snake_case`（如 `build_components`）
  - 常量：`UPPER_SNAKE_CASE`（如 `DEFAULT_LOG_FORMAT`）
  - 私有成员：前缀单下划线 `_private_method`

#### 代码格式化工具

**Black**（代码格式化）：
```bash
black pcb_pipeline/
black tests/
```

**isort**（导入排序）：
```bash
isort pcb_pipeline/
isort tests/
```

**flake8**（代码检查）：
```bash
flake8 pcb_pipeline/ tests/
```

**mypy**（类型检查，可选）：
```bash
mypy pcb_pipeline/
```

#### 代码示例

**好的代码：**
```python
from typing import List, Optional
from pathlib import Path

from pcb_pipeline.core.component import Component
from pcb_pipeline.parameters.base import ParameterComponentBuilder


def build_parameter_components(
    parameter_id: str,
    prompt_path: Path,
) -> List[Component]:
    """
    构建参数组件链。
    
    Args:
        parameter_id: 参数 ID
        prompt_path: 提示词文件路径
        
    Returns:
        组件列表
    """
    builder = ParameterComponentBuilder(...)
    return builder.build_components()
```

**不好的代码：**
```python
# 导入顺序混乱
from pcb_pipeline.core.component import Component
from typing import List
from pathlib import Path

# 函数名不符合规范
def BuildComponents(param_id, path):  # 应该使用 snake_case
    # 缺少文档字符串
    # 行长度过长
    result = some_very_long_function_call_that_exceeds_the_maximum_line_length_limit()
    return result
```

### 文档字符串规范

所有公共函数、类和方法都应该有文档字符串。使用 Google 风格：

```python
def process_document(
    file_path: Path,
    chunk_size: int = 500,
) -> List[str]:
    """
    处理文档并返回文本块列表。
    
    Args:
        file_path: 文档文件路径
        chunk_size: 文本块大小，默认 500
        
    Returns:
        文本块列表
        
    Raises:
        FileNotFoundError: 如果文件不存在
        ValueError: 如果 chunk_size <= 0
    """
    pass
```

### 类型提示

尽可能使用类型提示：

```python
from typing import List, Optional, Dict, Any

def extract_parameters(
    text: str,
    parameter_ids: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """提取参数。"""
    pass
```

### 注释规范

- **代码即文档**：优先使用清晰的代码和文档字符串，而不是注释
- **解释"为什么"**：注释应该解释代码的目的和原因，而不是"做什么"
- **避免冗余**：不要注释显而易见的代码

**好的注释：**
```python
# 使用 Qwen3 分词器进行 Token 计数，而不是字符计数
# 这样可以更准确地控制块大小，避免跨句切分
tokenizer = load_qwen_tokenizer()
```

**不好的注释：**
```python
# 加载分词器
tokenizer = load_qwen_tokenizer()  # 这是冗余的
```

## 提交规范

我们采用 [Conventional Commits](https://www.conventionalcommits.org/) 规范。

### 提交消息格式

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Type（类型）

- **feat**：新功能
- **fix**：Bug 修复
- **docs**：文档更新
- **style**：代码格式（不影响代码运行的变动）
- **refactor**：重构（既不是新功能也不是 Bug 修复）
- **perf**：性能优化
- **test**：测试相关
- **chore**：构建过程或辅助工具的变动
- **ci**：CI 配置文件和脚本的变动

### Scope（范围，可选）

- `api`：API 相关
- `pipeline`：流水线相关
- `retrieval`：检索相关
- `parameter`：参数相关
- `config`：配置相关
- `test`：测试相关
- `docs`：文档相关

### Subject（主题）

- 使用祈使句，现在时态："change" 而不是 "changed" 或 "changes"
- 首字母小写
- 结尾不加句号
- 长度不超过 50 个字符

### Body（正文，可选）

- 详细描述修改的内容和原因
- 可以包含多行
- 每行不超过 72 个字符

### Footer（可选）

- 关联 Issue：`Closes #123`
- 破坏性变更：`BREAKING CHANGE: 描述变更内容`

### 提交示例

**好的提交消息：**
```
feat(retrieval): 添加重排序功能

在 Chroma 检索后添加重排序步骤，提高检索结果的相关性。

- 集成重排序 API
- 添加重排序配置项
- 更新检索组件逻辑

Closes #45
```

```
fix(pipeline): 修复异步任务状态更新问题

修复任务状态在后台执行时未正确更新的问题。

BREAKING CHANGE: TaskManager.complete_task 方法签名已更改
```

```
docs(api): 更新 API 接口文档

添加新接口的详细说明和示例。
```

**不好的提交消息：**
```
更新代码  # 太模糊
fix bug  # 缺少类型和范围
feat: 添加功能  # 缺少详细描述
```

### 提交频率

- **小而频繁**：将大的改动拆分成多个小的、逻辑清晰的提交
- **原子性**：每个提交应该是一个完整的、可工作的改动
- **避免大提交**：单个提交不应该包含多个不相关的改动

## 代码审查

### Pull Request 要求

1. **PR 标题**：遵循提交消息规范
2. **PR 描述**：
   - 清晰描述改动内容
   - 说明改动的原因
   - 列出相关的 Issue
   - 包含测试说明
3. **代码质量**：
   - 所有测试通过
   - 代码符合风格规范
   - 没有明显的 Bug
   - 包含必要的文档更新

### 合并请求模板

创建合并请求时，请使用以下模板（CodeArts 平台会自动加载）：

```markdown
## 改动描述
<!-- 简要描述本次 PR 的改动内容 -->

## 改动类型
<!-- 请勾选适用的选项 -->
- [ ] 新功能
- [ ] Bug 修复
- [ ] 文档更新
- [ ] 代码重构
- [ ] 性能优化
- [ ] 测试相关

## 相关 Issue
<!-- 关联的 Issue 编号，如：Closes #123 -->

## 测试说明
<!-- 描述如何测试本次改动 -->

## 检查清单
- [ ] 代码遵循项目代码规范
- [ ] 已添加/更新相关测试
- [ ] 所有测试通过
- [ ] 已更新相关文档
- [ ] 代码已通过代码审查
```

### 审查流程

1. **提交合并请求**：在 CodeArts 平台创建合并请求
2. **自动检查**：CodeArts 自动运行代码检查、测试等（门禁检查）
3. **代码审查**：至少需要一名维护者审查
4. **修改反馈**：根据审查意见进行修改
5. **门禁通过**：确保所有门禁检查都通过
6. **合并**：审查通过后合并到 main 分支

> **注意**：CodeArts 支持设置合并请求门禁，必须满足所有门禁条件（代码检查、测试、评审等）才能合并代码。

### 审查要点

审查者会关注：

- **功能正确性**：代码是否实现了预期功能
- **代码质量**：是否符合代码规范
- **测试覆盖**：是否有足够的测试
- **文档完整性**：是否更新了相关文档
- **性能影响**：是否对性能有负面影响
- **安全性**：是否存在安全隐患

## 测试要求

### 测试覆盖率

- **最低要求**：新代码的测试覆盖率不低于 70%
- **关键路径**：核心业务逻辑的测试覆盖率应达到 90% 以上

### 测试类型

1. **单元测试**：测试单个函数或类
2. **集成测试**：测试组件之间的交互
3. **API 测试**：测试 API 接口

### 测试规范

- **测试文件命名**：`test_*.py`
- **测试函数命名**：`test_功能描述`
- **测试类命名**：`Test类名`

**示例：**
```python
import pytest
from pcb_pipeline.nodes.markdown_splitter import MarkdownSplitter

class TestMarkdownSplitter:
    """MarkdownSplitter 测试类。"""
    
    def test_split_document_basic(self):
        """测试基本文档切分功能。"""
        splitter = MarkdownSplitter()
        # ... 测试代码
        
    def test_split_document_with_min_chunk_size(self):
        """测试最小块大小合并功能。"""
        # ... 测试代码
```

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试文件
pytest tests/test_nodes.py

# 运行并查看覆盖率
pytest --cov=pcb_pipeline --cov-report=html

# 运行特定测试
pytest tests/test_nodes.py::TestMarkdownSplitter::test_split_document_basic
```

### 测试要求清单

- [ ] 新功能必须包含测试
- [ ] Bug 修复必须包含回归测试
- [ ] 所有测试必须通过
- [ ] 测试应该独立，不依赖执行顺序
- [ ] 测试应该快速执行（单个测试 < 1 秒）

## 文档要求

### 代码文档

- **公共 API**：所有公共函数、类和方法必须有文档字符串
- **复杂逻辑**：复杂算法和业务逻辑应该有注释说明
- **类型提示**：尽可能使用类型提示

### 用户文档

- **README.md**：保持更新，反映最新功能
- **API 文档**：更新 API 接口说明
- **配置文档**：更新配置项说明

### 开发文档

- **架构文档**：重大架构变更需要更新文档
- **设计决策**：重要的设计决策应该记录

### 文档更新清单

- [ ] 更新 README.md（如果影响用户）
- [ ] 更新 API 文档（如果修改了 API）
- [ ] 更新配置文档（如果添加了配置项）
- [ ] 更新开发文档（如果是架构变更）

## 问题报告

> **注意**：在 CodeArts 平台中，问题报告通过"工作项"（Issue）来管理。创建工作项时，请使用工作项模板（`.github/issue_template.md`）。

### Bug 报告

在 CodeArts 平台创建工作项（类型选择"Bug"），使用以下模板填写描述：

```markdown
## Bug 描述
<!-- 清晰简洁地描述 Bug -->

## 复现步骤
1. 执行 '...'
2. 点击 '...'
3. 看到错误

## 预期行为
<!-- 描述您期望发生什么 -->

## 实际行为
<!-- 描述实际发生了什么 -->

## 环境信息
- OS: [如：Windows 10, Ubuntu 20.04]
- Python 版本: [如：3.9.0]
- 项目版本: [如：0.1.0]

## 日志/错误信息
```
<!-- 粘贴相关日志或错误信息 -->
```

## 附加信息
<!-- 任何其他相关信息 -->
```

### 安全漏洞

**请勿在公开工作项中报告安全漏洞！**

如果发现安全漏洞，请通过以下方式报告：
- 发送邮件至：[安全邮箱]
- 或通过 CodeArts 平台的私密渠道联系维护者
- 或通过其他私密渠道联系维护者

## 功能请求

### 功能请求

在 CodeArts 平台创建工作项（类型选择"需求"），使用以下模板填写描述：

```markdown
## 功能描述
<!-- 清晰简洁地描述您想要的功能 -->

## 使用场景
<!-- 描述该功能的使用场景和解决的问题 -->

## 建议的实现方式
<!-- 如果您有实现建议，请描述 -->

## 替代方案
<!-- 描述您考虑过的替代方案 -->

## 附加信息
<!-- 任何其他相关信息 -->
```

## 常见问题

### Q: 如何开始贡献？

A: 从小的改动开始，比如：
- 修复文档中的错别字
- 添加测试用例
- 修复小的 Bug
- 改进代码注释

### Q: 如何选择要处理的问题？

A: 在 CodeArts 平台查看工作项列表，寻找优先级较高或适合新手的任务。可以按优先级、类型、状态等筛选工作项。

### Q: 代码审查需要多长时间？

A: 通常在 1-3 个工作日内会有反馈。如果超过一周没有反馈，可以礼貌地提醒维护者。

### Q: 如何更新我的本地仓库？

A:
```bash
git fetch origin
git checkout main
git pull origin main
```

> **注意**：CodeArts 平台通常不需要 Fork，直接在项目下创建分支即可。

### Q: 提交前需要运行哪些检查？

A: 建议运行：
```bash
# 代码格式化
black pcb_pipeline/ tests/
isort pcb_pipeline/ tests/

# 代码检查
flake8 pcb_pipeline/ tests/

# 运行测试
pytest

# 检查覆盖率
pytest --cov=pcb_pipeline --cov-report=term-missing
```

## 获取帮助

如果您在贡献过程中遇到问题：

1. 查看本文档和 [CodeArts 使用指南](docs/CODEARTS_GUIDE.md)
2. 搜索已有的工作项和合并请求
3. 在工作项中提问或添加评论
4. 联系维护者

## 致谢

感谢所有为 PCB-LLM 项目做出贡献的开发者！

---

**最后更新**：2025-01-XX

