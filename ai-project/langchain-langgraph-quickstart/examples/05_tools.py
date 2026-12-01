"""Tools 工具"""

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langchain_core.messages import HumanMessage, ToolMessage


# 按脚本位置定位配置，终端与 IDE 运行时使用同一份 .env。
load_dotenv(Path(__file__).resolve().parents[1] / ".env", override=True)


def create_model():
    """读取本章配置，创建 DeepSeek 聊天模型；初始化不会发送问题。"""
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


def demo_define_tool() -> None:
    """手动调用工具，无需模型密钥或网络请求。"""
    result = add.invoke({"a": 10, "b": 20})
    print(result)  # 30；字典键名对应函数参数。


def demo_tool_call() -> None:
    """演示一轮工具请求、执行与结果回传。"""
    model = create_model()
    model_with_tools = model.bind_tools([add])
    messages = [HumanMessage(content="请使用 add 计算 10 加 20。")]

    # 1、模型选择工具，只返回调用请求，不执行 Python 函数。
    reply = model_with_tools.invoke(messages)
    messages.append(reply)

    # 2、执行每个请求，使用原调用 ID 回传工具结果。
    for call in reply.tool_calls:
        result = add.invoke(call["args"])
        messages.append(ToolMessage(content=str(result), tool_call_id=call["id"]))

    # 3、模型根据结果组织回答；Agent 可以自动管理这种循环。
    print(model.invoke(messages).content)


if __name__ == "__main__":
    # demo_define_tool()
    demo_tool_call()
