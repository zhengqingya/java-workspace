"""结构化输出"""

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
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


class Contact(BaseModel):
    """联系人信息。"""

    name: str = Field(description="姓名")
    email: str | None = Field(default=None, description="邮箱，未提及时为空")


def demo_pydantic() -> None:
    """创建结构化数据，无需调用模型。"""
    contact = Contact(name="郑清")
    print(contact.model_dump())  # {'name': '郑清', 'email': None}


def demo_structured_output() -> None:
    """让支持工具调用的模型返回 Contact 对象。"""
    model = create_model()
    # 1、指定结果格式，通过工具调用提取字段。
    extractor = model.with_structured_output(Contact, method="function_calling")
    # 2、读取解析后的对象，也可转成字典供业务代码使用。
    contact = extractor.invoke("郑清的邮箱是 it@example.com。")
    print(contact.name)
    print(contact.model_dump())


def demo_include_raw() -> None:
    """同时查看原始消息、解析结果及解析错误。"""
    model = create_model()
    extractor = model.with_structured_output(
        Contact, method="function_calling", include_raw=True,
    )
    result = extractor.invoke("联系人叫郑清，未提供邮箱。")
    print(result["raw"])
    print(result["parsed"])
    print(result["parsing_error"])  # 解析成功时为 None；网络错误仍可能抛出。


if __name__ == "__main__":
    # demo_pydantic()
    # demo_structured_output()
    demo_include_raw()
