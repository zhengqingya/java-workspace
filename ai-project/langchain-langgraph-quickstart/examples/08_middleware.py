"""中间件"""

import os
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.agents.middleware import (
    ModelCallLimitMiddleware,
    ToolRetryMiddleware,
    wrap_model_call,
)
from langchain.tools import tool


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


@tool
def read_order(order_id: str) -> str:
    """查询订单状态，此处模拟接口超时。"""
    timestamp = datetime.now().time().isoformat(timespec="milliseconds")
    print(f"[{timestamp}] 正在查询订单：{order_id}", flush=True)
    raise TimeoutError("模拟订单接口超时")


@wrap_model_call
def log_model_call(request, handler):
    """记录一次模型请求的开始和结束。"""
    print("开始调用模型")
    response = handler(request)  # 执行一次，避免日志处理导致重复请求。
    print("模型调用结束")
    return response


def demo_model_call_limit() -> None:
    """限制一次 Agent 任务中的模型请求次数。"""
    agent = create_agent(
        model=create_model(),
        tools=[add],
        system_prompt="遇到整数加法时使用 add 工具。",
        middleware=[ModelCallLimitMiddleware(run_limit=1)],
    )
    # 1、Agent 把“请计算 10 加 20。”发给模型，模型返回 add(10, 20) 调用请求。这算第 1 次模型调用。
    # 2、Python 执行 1 次 add，得到 30，模型调用次数仍为 1。
    # 3、Agent 准备把原问题、工具调用请求和结果 30 一起发给模型生成回答。run_limit=1 在第 2 次请求发出前拦截。
    result = agent.invoke({
        "messages": [{"role": "user", "content": "请计算 10 加 20。"}]
    })
    print(result["messages"][-1].content)


def demo_tool_retry() -> None:
    """模拟查询订单持续超时，演示工具重试。"""
    agent = create_agent(
        model=create_model(),
        tools=[read_order],
        system_prompt="查询订单时必须调用 read_order 工具。",
        middleware=[ToolRetryMiddleware(
            max_retries=3,  # 首次失败后最多再试 3 次。
            initial_delay=1,  # 首次重试的基础等待时间为 1 秒。
            backoff_factor=2,  # 每次重试的基础等待时间比上次翻倍。
            max_delay=3,  # 基础等待时间上限为 3 秒。
            jitter=True,  # 等待时间随机浮动 ±25%，减少同时重试。
            retry_on=(TimeoutError,),  # 只在工具抛出 TimeoutError 时重试。
            on_failure="error",  # 重试耗尽后抛出最后一次异常。
        )],
    )
    # 1、模型收到查询订单 A001 的问题，只请求 1 次 read_order("A001")。
    # 2、连续超时时，三次重试的基础等待时间依次为 1、2、3 秒。
    # 3、read_order 最多执行 4 次（首次 + 3 次重试），仍超时则由外层 except 处理。
    try:
        result = agent.invoke({
            "messages": [{"role": "user", "content": "请查询订单 A001 的状态。"}]
        })
        print(result["messages"][-1].content)
    except TimeoutError:
        print("重试后仍超时，请稍后再试。")


def demo_custom_middleware() -> None:
    """用自定义中间件观察模型调用前后。"""
    agent = create_agent(model=create_model(), middleware=[log_model_call])
    # 每次调用模型：打印“开始调用模型” → handler(request) 发送请求并等待回复 → 打印“模型调用结束”。
    result = agent.invoke({
        "messages": [{"role": "user", "content": "你好"}]
    })
    print(result["messages"][-1].content)


if __name__ == "__main__":
    # demo_model_call_limit()
    # demo_tool_retry()
    demo_custom_middleware()
