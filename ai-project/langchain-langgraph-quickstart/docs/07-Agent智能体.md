# Agent 智能体

- [Agent 文档](https://docs.langchain.com/oss/python/langchain/agents)
- [Agent 结构化输出文档](https://docs.langchain.com/oss/python/langchain/structured-output)
- [章节代码](../examples/07_agents.py)

### 1、环境准备

#### 1.1、模型配置

在项目根目录运行示例。先填写 `.env`，再初始化本章的 `model`。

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

下面示例复用本章的 `model`，模型需支持工具调用。

### 2、让 Agent 自动使用工具

#### 2.1、快速理解

Agent 把「模型选择工具 → 执行工具 → 回传结果 → 继续判断」串起来，直到完成回答。

#### 2.2、示例

```python
from langchain.agents import create_agent
from langchain.tools import tool


@tool
def add(a: int, b: int) -> int:
    """计算两个整数之和。"""
    return a + b


agent = create_agent(
    model=model,
    tools=[add],
    system_prompt="遇到整数加法时使用 add 工具，回答简洁。",
)

result = agent.invoke({
    "messages": [{"role": "user", "content": "10 加 20 等于多少？"}]
})

print(result["messages"][-1].content)  # 最后一条消息是回答。
```

### 3、Agent 的结构化结果

#### 3.1、快速理解

Agent 用 `response_format` 指定输出格式，结果从 `structured_response` 读取；普通文本回答则从 `messages` 中读取。

#### 3.2、示例

```python
from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from pydantic import BaseModel, Field


class Contact(BaseModel):
    """联系人信息。"""

    name: str = Field(description="姓名")
    email: str | None = Field(default=None, description="邮箱，未提及时为空")


agent = create_agent(
    model=model,
    response_format=ToolStrategy(Contact),  # 通过工具调用生成结构化结果。
)

result = agent.invoke({
    "messages": [{"role": "user", "content": "郑清，邮箱 it@example.com"}]
})
contact = result["structured_response"]
print(contact.model_dump())
```

### 4、Agent 流式输出

#### 4.1、快速理解

`stream_mode="messages"` 逐块返回模型消息，适合边生成边显示回答。

#### 4.2、示例

```python
from langchain.agents import create_agent

agent = create_agent(model=model)
for chunk, _ in agent.stream(
    {"messages": [{"role": "user", "content": "用两句话介绍 Python。"}]},
    stream_mode="messages",
):
    print(chunk.content, end="", flush=True)
print()
```
