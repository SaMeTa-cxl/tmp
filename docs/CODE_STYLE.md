# 代码风格指南

本文档详细说明 PCB-LLM 项目的代码风格规范。

## 目录

- [Python 代码风格](#python-代码风格)
- [命名规范](#命名规范)
- [文档字符串](#文档字符串)
- [类型提示](#类型提示)
- [注释规范](#注释规范)
- [导入规范](#导入规范)
- [代码格式化工具](#代码格式化工具)

## Python 代码风格

### 基本规则

- **缩进**：使用 4 个空格，不使用 Tab
- **行长度**：每行最多 88 个字符（Black 默认值）
- **空行**：
  - 顶层函数和类定义之间用两个空行
  - 类内方法定义之间用一个空行
  - 函数内逻辑块之间用一个空行
- **引号**：使用双引号（Black 默认）

### 示例

**好的代码：**
```python
from typing import List, Optional
from pathlib import Path

from pcb_pipeline.core.component import Component


class ParameterBuilder:
    """参数构建器。"""
    
    def __init__(self, parameter_id: str):
        self.parameter_id = parameter_id
        self.components: List[Component] = []
    
    def build(self) -> List[Component]:
        """构建组件列表。"""
        return self.components
```

**不好的代码：**
```python
# 缩进不一致，使用 Tab
class ParameterBuilder:
	def __init__(self, parameter_id):
		self.parameter_id = parameter_id  # 行长度超过 88 个字符，且缺少类型提示
```

## 命名规范

### 类名

使用 `PascalCase`（大驼峰）：

```python
class ParameterSpec:
    pass

class ParameterComponentBuilder:
    pass

class ExecutionContext:
    pass
```

### 函数和变量名

使用 `snake_case`（小写下划线）：

```python
def build_components():
    pass

def extract_parameters():
    pass

parameter_id = "layers"
chunk_size = 500
```

### 常量

使用 `UPPER_SNAKE_CASE`（大写下划线）：

```python
DEFAULT_LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
MAX_CHUNK_SIZE = 2048
MIN_CHUNK_SIZE = 100
```

### 私有成员

使用单下划线前缀表示私有成员：

```python
class ParameterSpec:
    def __init__(self):
        self._internal_cache = {}  # 私有属性
        self.public_field = "value"  # 公共属性
    
    def _private_method(self):  # 私有方法
        pass
    
    def public_method(self):  # 公共方法
        pass
```

### 特殊方法

使用双下划线前缀和后缀（魔术方法）：

```python
class ParameterSpec:
    def __init__(self):
        pass
    
    def __str__(self) -> str:
        return f"ParameterSpec({self.parameter_id})"
    
    def __repr__(self) -> str:
        return self.__str__()
```

## 文档字符串

### Google 风格

所有公共函数、类和方法都应该有文档字符串，使用 Google 风格：

```python
def process_document(
    file_path: Path,
    chunk_size: int = 500,
    chunk_overlap: int = 50,
) -> List[str]:
    """
    处理文档并返回文本块列表。
    
    Args:
        file_path: 文档文件路径
        chunk_size: 文本块大小，默认 500
        chunk_overlap: 块重叠大小，默认 50
        
    Returns:
        文本块列表，每个块是一个字符串
        
    Raises:
        FileNotFoundError: 如果文件不存在
        ValueError: 如果 chunk_size <= 0 或 chunk_overlap < 0
        
    Example:
        >>> chunks = process_document(Path("doc.md"), chunk_size=500)
        >>> len(chunks)
        10
    """
    pass
```

### 类文档字符串

```python
class ParameterSpec:
    """
    参数规格定义。
    
    包含参数的元数据、提示词路径和组件工厂函数。
    
    Attributes:
        parameter_id: 参数唯一标识符
        name: 参数名称（中英文）
        description: 参数描述
        compression_prompt_path: 压缩提示词文件路径
        format_prompt_path: 格式提示词文件路径（可选）
        
    Example:
        >>> spec = ParameterSpec(
        ...     parameter_id="layers",
        ...     name="Layer",
        ...     description="PCB 层数",
        ...     compression_prompt_path=Path("prompts/layers.md"),
        ... )
    """
    pass
```

## 类型提示

### 基本类型

```python
from typing import List, Dict, Optional, Union, Tuple

def process_text(text: str) -> str:
    """处理文本。"""
    pass

def get_items() -> List[str]:
    """获取项目列表。"""
    pass

def get_config() -> Dict[str, Any]:
    """获取配置。"""
    pass

def find_item(key: str) -> Optional[str]:
    """查找项目，可能返回 None。"""
    pass
```

### 复杂类型

```python
from typing import List, Dict, Optional, Union, Tuple, Any
from pathlib import Path

def process_files(
    file_paths: List[Path],
    options: Optional[Dict[str, Any]] = None,
) -> Tuple[List[str], int]:
    """
    处理文件列表。
    
    Returns:
        元组，包含处理结果列表和总数
    """
    pass

def format_output(
    data: Union[str, Dict[str, Any], List[Any]],
) -> str:
    """格式化输出。"""
    pass
```

### 类型别名

对于复杂的类型，可以使用类型别名：

```python
from typing import Dict, List, Any

# 类型别名
ParameterResult = Dict[str, Any]
ParameterList = List[ParameterResult]

def extract_parameters() -> ParameterList:
    """提取参数列表。"""
    pass
```

## 注释规范

### 代码即文档

优先使用清晰的代码和文档字符串，而不是注释：

**好的做法：**
```python
def calculate_chunk_count(text_length: int, chunk_size: int) -> int:
    """计算文本块数量。"""
    return (text_length + chunk_size - 1) // chunk_size
```

**不好的做法：**
```python
# 计算文本块数量
def calc(text_len, chunk_size):  # 函数名不清晰，缺少类型提示
    # 使用向上取整的方式计算
    return (text_len + chunk_size - 1) // chunk_size
```

### 解释"为什么"

注释应该解释代码的目的和原因，而不是"做什么"：

**好的注释：**
```python
# 使用 Qwen3 分词器进行 Token 计数，而不是字符计数
# 这样可以更准确地控制块大小，避免跨句切分
tokenizer = load_qwen_tokenizer()
token_count = tokenizer.encode(text, add_special_tokens=False)
```

**不好的注释：**
```python
# 加载分词器
tokenizer = load_qwen_tokenizer()  # 这是冗余的，代码已经很清楚
# 编码文本
token_count = tokenizer.encode(text, add_special_tokens=False)
```

### TODO 注释

使用 TODO 注释标记待办事项：

```python
# TODO: 优化大文件处理性能
# TODO(用户名): 添加缓存机制
# FIXME: 修复边界情况处理
```

## 导入规范

### 导入顺序

1. 标准库导入
2. 第三方库导入
3. 本地应用/库导入

每组之间用一个空行分隔：

```python
# 标准库
import asyncio
from pathlib import Path
from typing import List, Optional

# 第三方库
from fastapi import FastAPI
from pydantic import BaseModel

# 本地库
from pcb_pipeline.core.component import Component
from pcb_pipeline.parameters.base import ParameterComponentBuilder
```

### 导入格式

- 使用绝对导入，避免相对导入
- 每个导入占一行
- 使用 `isort` 自动排序

**好的做法：**
```python
from pcb_pipeline.core.component import Component
from pcb_pipeline.parameters.base import ParameterComponentBuilder
```

**不好的做法：**
```python
# 相对导入
from ..core.component import Component
from .base import ParameterComponentBuilder

# 一行多个导入
from pcb_pipeline.core.component import Component, Pipeline, Node
```

## 代码格式化工具

### Black

自动格式化 Python 代码：

```bash
# 格式化整个目录
black pcb_pipeline/
black tests/

# 检查但不修改
black --check pcb_pipeline/

# 格式化单个文件
black pcb_pipeline/nodes/markdown_splitter.py
```

### isort

自动排序和格式化导入：

```bash
# 排序导入
isort pcb_pipeline/
isort tests/

# 检查但不修改
isort --check-only pcb_pipeline/

# 与 Black 兼容
isort --profile=black pcb_pipeline/
```

### flake8

代码风格和错误检查：

```bash
# 检查代码
flake8 pcb_pipeline/ tests/

# 忽略特定错误
flake8 --ignore=E203,W503 pcb_pipeline/

# 显示统计信息
flake8 --statistics pcb_pipeline/
```

### 配置文件

项目已配置 `.editorconfig` 和 `.pre-commit-config.yaml`，建议：

1. **安装 pre-commit**：
   ```bash
   pip install pre-commit
   pre-commit install
   ```

2. **自动检查**：每次提交时自动运行格式化工具

3. **手动运行**：
   ```bash
   pre-commit run --all-files
   ```

## 常见问题

### Q: 如何处理长行？

A: 使用括号、反斜杠或自然换行：

```python
# 好的做法：使用括号
result = some_function(
    argument1,
    argument2,
    argument3,
)

# 好的做法：自然换行
if (condition1 and condition2 and
    condition3 and condition4):
    pass
```

### Q: 如何处理复杂的条件判断？

A: 提取为变量或函数：

```python
# 好的做法
is_valid = (
    parameter_id is not None and
    parameter_id in PARAMETER_MAP and
    len(parameter_id) > 0
)
if is_valid:
    process_parameter(parameter_id)

# 不好的做法
if (parameter_id is not None and
    parameter_id in PARAMETER_MAP and
    len(parameter_id) > 0):
    process_parameter(parameter_id)
```

### Q: 如何处理异常？

A: 使用具体的异常类型，提供有意义的错误消息：

```python
# 好的做法
if not file_path.exists():
    raise FileNotFoundError(
        f"Parameter prompt file not found: {file_path}"
    )

# 不好的做法
if not file_path.exists():
    raise Exception("File not found")  # 太通用
```

## 参考资源

- [PEP 8 -- Style Guide for Python Code](https://www.python.org/dev/peps/pep-0008/)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)
- [Black Documentation](https://black.readthedocs.io/)
- [isort Documentation](https://pycqa.github.io/isort/)
- [flake8 Documentation](https://flake8.pycqa.org/)

---

**最后更新**：2025-01-XX

