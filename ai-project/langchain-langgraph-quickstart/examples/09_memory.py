"""上下文与记忆"""

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.agents.middleware import SummarizationMiddleware
from langchain.tools import ToolRuntime, tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore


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
def read_language(runtime: ToolRuntime[dict]) -> str:
    """读取当前用户偏好的语言。"""
    item = runtime.store.get(("users", runtime.context["user_id"]), "preferences")
    return item.value["language"]


def demo_memory_comparison() -> None:
    """用同一个问题对照会话历史和跨会话保存的用户偏好。"""
    agent = create_agent(model=create_model(), checkpointer=InMemorySaver())
    question = {"role": "user", "content": "我设置的回复语言是什么？"}

    # 1、同一段对话只追加新问题，Agent 从 chat-001 的历史消息中找到偏好。
    chat_1 = {"configurable": {"thread_id": "chat-001"}}
    agent.invoke(
        {"messages": [{"role": "user", "content": "我偏好用英语接收回复。"}]},
        config=chat_1,
    )
    reply = agent.invoke({"messages": [question]}, config=chat_1)
    print("同一会话：", reply["messages"][-1].content)

    # 2、程序把偏好写入用户资料，之后可以按郑清的用户 ID 读取。
    store = InMemoryStore()
    user_id = "u001"
    namespace = ("users", user_id)
    store.put(namespace, "preferences", {"language": "英语"})

    # 3、新会话取回偏好，连同原来的问题一起交给模型。
    chat_2 = {"configurable": {"thread_id": "chat-002"}}
    language = store.get(namespace, "preferences").value["language"]
    reply = agent.invoke(
        {"messages": [
            {"role": "system", "content": f"当前用户设置的回复语言是{language}。"},
            question,
        ]},
        config=chat_2,
    )
    print("新会话：", reply["messages"][-1].content)


def demo_summarization() -> None:
    """在同一会话中连续提问，打印每轮回答和生成的摘要。"""
    model = create_model()
    agent = create_agent(
        model=model,
        checkpointer=InMemorySaver(),
        middleware=[SummarizationMiddleware(
            model=model,  # 用这个模型生成摘要。
            trigger=("tokens", 10),  # 演示用低阈值，对话达到 10 个 token 时检查是否生成摘要。
            keep=("messages", 2),  # 保留最近 2 条原文，有更早的消息才生成摘要。
        )],
    )
    # 1、第一问只有 1 条消息，保留原文。
    # 第二问发出时，3 条消息合计已达阈值。第一问压成摘要，第一轮回答和第二问保留原文。
    config = {"configurable": {"thread_id": "summary-001"}}
    questions = [
        "我叫郑清，Python 入门先学什么？",
        "第一天怎么练？",
        "我叫什么？",
    ]
    for turn, question in enumerate(questions, start=1):
        result = agent.invoke({"messages": [{"role": "user", "content": question}]}, config=config)
        messages = result["messages"]
        print(f"第 {turn} 轮回答：", messages[-1].content)

        # 2、中间件会把摘要放在消息列表开头，并标记来源。
        if messages[0].additional_kwargs.get("lc_source") == "summarization":
            print("对话摘要：", messages[0].content)
        else:
            print("尚未触发摘要")


def demo_long_term_memory() -> None:
    """按用户存取偏好，无需模型密钥。"""
    store = InMemoryStore()
    namespace = ("users", "u001")
    store.put(namespace, "preferences", {"language": "英语"})
    item = store.get(namespace, "preferences")
    print(item.value["language"])
    # 可跨会话使用，但这个内存 Store 在进程退出后仍会丢失。


def demo_runtime_context() -> None:
    """工具通过运行上下文读取用户资料。"""
    # 1、保存用户偏好；保存本身不会自动把资料提供给模型。
    store = InMemoryStore()
    store.put(("users", "u001"), "preferences", {"language": "英语"})
    agent = create_agent(
        model=create_model(),
        tools=[read_language],
        system_prompt="查询用户偏好时使用 read_language 工具。",
        context_schema=dict,
        store=store,
    )
    # 2、用户 ID 由程序注入，工具读取对应资料，再交给模型回答。
    result = agent.invoke(
        {"messages": [{"role": "user", "content": "我设置的回复语言是什么？"}]},
        context={"user_id": "u001"},
    )
    print(result["messages"][-1].content)


if __name__ == "__main__":
    # demo_memory_comparison()
    # demo_summarization()
    # demo_long_term_memory()
    demo_runtime_context()
