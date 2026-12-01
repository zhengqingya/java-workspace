"""Agent 智能体"""

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from langchain.tools import tool
from pydantic import BaseModel, Field


# 从项目根目录加载 .env，兼容终端和 IDE。
load_dotenv(Path(__file__).resolve().parents[1] / ".env", override=True)


def create_model():
    """读取配置，创建 DeepSeek 模型。"""
    return init_chat_model(
        model=os.environ["DEEPSEEK_MODEL"],
        model_provider="deepseek",
        api_key=os.environ["DEEPSEEK_API_KEY"],
        api_base=os.environ["DEEPSEEK_BASE_URL"],
        extra_body={"thinking": {"type": "disabled"}},  # 工具示例使用非思考模式。
        temperature=0.2,  # 值越低越确定/保守，值越高越随机/有创意。
        timeout=30,  # 请求超时设为 30 秒。
        max_retries=2,  # 遇到超时等临时错误时，最多再试 2 次。
    )


@tool
def add(a: int, b: int) -> int:
    """计算两个整数之和。"""
    return a + b


class Contact(BaseModel):
    """联系人信息。"""

    name: str = Field(description="姓名")
    email: str | None = Field(default=None, description="邮箱，未提及时为空")


def demo_agent_tools() -> None:
    """让 Agent 自动选择、执行工具并回答。"""
    # 1、把模型、工具及使用规则交给 Agent。
    agent = create_agent(
        model=create_model(),
        tools=[add],
        system_prompt="遇到整数加法时使用 add 工具，回答简洁。",
    )
    # 2、从 Agent 返回的状态中读取最后一条消息。
    result = agent.invoke({
        "messages": [{"role": "user", "content": "10 加 20 等于多少？"}]
    })
    print(result["messages"][-1].content)


def demo_agent_structured_output() -> None:
    """通过工具调用策略提取结构化结果。"""
    agent = create_agent(
        model=create_model(),
        response_format=ToolStrategy(Contact),
    )
    result = agent.invoke({
        "messages": [{"role": "user", "content": "郑清，邮箱 it@example.com"}]
    })
    contact = result["structured_response"]
    print(contact.model_dump())


def demo_agent_stream() -> None:
    """逐块输出 Agent 生成的消息。"""
    agent = create_agent(model=create_model())
    for chunk, _ in agent.stream(
        {"messages": [{"role": "user", "content": "用两句话介绍 Python。"}]},
        stream_mode="messages",
    ):
        print(chunk.content, end="", flush=True)
    print()


if __name__ == "__main__":
    # demo_agent_tools()
    # demo_agent_structured_output()
    demo_agent_stream()
