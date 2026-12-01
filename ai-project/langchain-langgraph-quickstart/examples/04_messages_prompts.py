"""消息与提示词模板"""

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from langchain_core.prompts import ChatPromptTemplate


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


def demo_messages() -> None:
    """用消息角色区分规则与用户问题。"""
    model = create_model()
    messages = [
        {"role": "system", "content": "你是 Python 老师，回答简短易懂。"},
        {"role": "user", "content": "什么是列表？"},
    ]
    print(model.invoke(messages).content)


def demo_history() -> None:
    """在同一列表中保存历史，完成两轮对话。"""
    model = create_model()
    # 1、保存首轮问题及完整回复，保留可能携带的工具调用信息。
    messages = [HumanMessage(content="我是程序员郑清。")]
    messages.append(model.invoke(messages))
    # 2、追加新问题，连同历史一起交给模型。
    messages.append(HumanMessage(content="我叫什么名字？"))
    print(model.invoke(messages).content)


def demo_prompt_template() -> None:
    """填充模板变量，再调用模型。"""
    model = create_model()
    # 1、固定回答规则，用占位符接收变化的内容。
    prompt = ChatPromptTemplate.from_messages([
        ("system", "你是{subject}老师，每次最多回答两句话。"),
        ("human", "{question}"),
    ])
    prompt_value = prompt.invoke({
        "subject": "Python",
        "question": "什么是字典？",
    })
    # 2、模板只组织消息，这一步才会请求模型。
    print(model.invoke(prompt_value).content)


if __name__ == "__main__":
    demo_messages()
    # demo_history()
    # demo_prompt_template()
