"""模型的创建与调用"""

import asyncio
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model


# 从项目根目录加载 .env，兼容终端和 IDE。
load_dotenv(Path(__file__).resolve().parents[1] / ".env", override=True)


def create_model():
    """读取配置，创建 DeepSeek 模型。"""
    return init_chat_model(
        model=os.environ["DEEPSEEK_MODEL"],
        model_provider="deepseek",
        api_key=os.environ["DEEPSEEK_API_KEY"],
        api_base=os.environ["DEEPSEEK_BASE_URL"],
        temperature=0.2,  # 值越低越确定/保守，值越高越随机/有创意。
        timeout=30,  # 请求超时设为 30 秒。
        max_retries=2,  # 遇到超时等临时错误时，最多再试 2 次。
    )


def demo_init_model() -> None:
    """初始化模型，查看实际使用的模型类。"""
    model = create_model()
    print(type(model).__name__)


def demo_invoke() -> None:
    """发送一次请求，读取正文与 Token 用量。"""
    model = create_model()
    response = model.invoke("用一句话解释什么是 LangChain。")
    print(response.content)
    print(response.usage_metadata)  # 部分服务不返回 Token 用量。


def demo_stream() -> None:
    """边生成边输出，每块不一定是一个字。"""
    model = create_model()
    for chunk in model.stream("用三句话介绍 Python。"):
        print(chunk.content, end="", flush=True)
    print()


def demo_batch() -> None:
    """并发处理独立问题，结果保持输入顺序。"""
    model = create_model()
    questions = ["苹果的英文是什么？", "香蕉的英文是什么？"]
    responses = model.batch(questions, config={"max_concurrency": 2})
    for question, response in zip(questions, responses):
        print(question, response.content)


async def demo_ainvoke() -> None:
    """使用 await 等待异步调用结果。"""
    model = create_model()
    response = await model.ainvoke("用一句话介绍异步编程。")
    print(response.content)


def demo_deepseek() -> None:
    """直接使用 ChatDeepSeek，与统一初始化接口对照。"""
    from langchain_deepseek import ChatDeepSeek

    model = ChatDeepSeek(
        model=os.environ["DEEPSEEK_MODEL"],
        api_key=os.environ["DEEPSEEK_API_KEY"],
        api_base=os.environ["DEEPSEEK_BASE_URL"],
    )
    print(model.invoke("你是什么模型？").content)


def demo_zhipuai() -> None:
    """调用智谱，只需填写智谱相关配置。"""
    from langchain_community.chat_models import ChatZhipuAI

    model = ChatZhipuAI(
        model=os.environ["ZHIPUAI_MODEL"],
        api_key=os.environ["ZHIPUAI_API_KEY"],
        # 使用字段名接收选填的完整接口地址，避免空别名覆盖默认值。
        zhipuai_api_base=os.getenv("ZHIPUAI_BASE_URL"),
    )
    print(model.invoke("你是什么模型？").content)


def demo_tongyi() -> None:
    """通过 OpenAI 兼容接口调用千问。"""
    from langchain_openai import ChatOpenAI

    # ChatOpenAI 使用兼容协议；实际服务商和模型由地址、模型名决定。
    model = ChatOpenAI(
        model=os.environ["DASHSCOPE_MODEL"],
        api_key=os.environ["DASHSCOPE_API_KEY"],
        base_url=os.environ["DASHSCOPE_BASE_URL"],
        timeout=30,  # 请求超时设为 30 秒。
        max_retries=2,  # 遇到超时等临时错误时，最多再试 2 次。
    )
    print(model.invoke("你是什么模型？").content)


if __name__ == "__main__":
    demo_init_model()
    # demo_invoke()
    # demo_stream()
    # demo_batch()
    # asyncio.run(demo_ainvoke())
    # demo_deepseek()
    # demo_zhipuai()
    # demo_tongyi()
