"""LangSmith"""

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


def demo_tracing() -> None:
    """记录一次模型调用，在 LangSmith 中查看。"""
    model = create_model()
    # .env 中开启 LANGSMITH_TRACING 后，输入和输出会上传到 LangSmith。
    response = model.invoke(
        "用一句话介绍 LangChain。",
        config={"run_name": "入门问答"},
    )
    print(response.content)
    print("在 LangSmith 控制台查看 .env 中 LANGSMITH_PROJECT 对应的项目。")


if __name__ == "__main__":
    demo_tracing()
