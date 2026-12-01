# Tools 工具

- [工具文档](https://docs.langchain.com/oss/python/langchain/tools)
- [章节代码](../examples/05_tools.py)

### 1、环境准备

#### 1.1、模型配置

使用已安装项目依赖的 Python 环境，在项目内运行。将以下配置填入项目根目录的 `.env`，再执行准备代码；后续示例使用本章的 `model`。

```dotenv
DEEPSEEK_API_KEY=替换为自己的密钥
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=替换为可用的模型名称
```

#### 1.2、初始化模型

```python
import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv(override=True)
model = init_chat_model(
    model=os.environ["DEEPSEEK_MODEL"],
    model_provider="deepseek",
    api_key=os.environ["DEEPSEEK_API_KEY"],
    api_base=os.environ["DEEPSEEK_BASE_URL"],
    extra_body={"thinking": {"type": "disabled"}},  # 工具示例使用非思考模式。
)
```

第 2 节只调用本地函数，可直接运行；第 3 节需要先执行环境准备，并使用支持工具调用的模型。

### 2、用 tool 定义工具

#### 2.1、快速理解

给函数加上 `@tool` 即可定义工具：类型注解说明参数类型，文档字符串说明工具用途。

#### 2.2、示例

```python
from langchain.tools import tool


@tool
def add(a: int, b: int) -> int:
    """计算两个整数之和。"""
    return a + b


# 手动调用工具：字典键名对应函数参数，不请求大模型。
result = add.invoke({"a": 10, "b": 20})
print(result)  # 输出：30
```

### 3、一次工具调用的完整过程

#### 3.1、快速理解

`bind_tools()` 告诉模型有哪些工具，模型返回调用请求后，需要程序执行工具并回传结果；它不会自动执行 Python 函数。

#### 3.2、示例

```python
from langchain.tools import tool
from langchain_core.messages import HumanMessage, ToolMessage


@tool
def add(a: int, b: int) -> int:
    """计算两个整数之和。"""
    return a + b


# 本例演示一轮工具请求与结果回传。
model_with_tools = model.bind_tools([add])
messages = [HumanMessage(content="请使用 add 计算 10 加 20。")]

# 1、模型决定是否调用工具，调用请求放在 tool_calls 中。
reply = model_with_tools.invoke(messages)
messages.append(reply)

# 2、执行请求并回传；一次模型回答可能包含多个工具调用。
for call in reply.tool_calls:
    result = add.invoke(call["args"])
    messages.append(ToolMessage(
        content=str(result),
        tool_call_id=call["id"],  # 结果必须对应原来的调用 ID。
    ))

# 3、模型根据工具结果组织回答；Agent 可以自动管理这类循环。
print(model.invoke(messages).content)
```
