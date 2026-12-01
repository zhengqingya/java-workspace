"""LangGraph 快速入门"""

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition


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
def quote_strawberry(scoops: int) -> str:
    """查询草莓冰淇淋的总价，scoops 为购买的球数。"""
    unit_price = 4
    return f"草莓冰淇淋每球 {unit_price} 元，{scoops} 球共 {scoops * unit_price} 元。"


def build_graph():
    """把模型和收银工具连成一张能按需查价的图。"""
    # 1、模型看到工具的名称、用途和参数，价格由工具实际执行后给出。
    tools = [quote_strawberry]
    model_with_tools = create_model().bind_tools(tools)

    def call_model(state: MessagesState):
        """读取已有消息，返回本轮新增的回答或工具调用请求。"""
        reply = model_with_tools.invoke(state["messages"])
        return {"messages": [reply]}

    # 2、两个节点共用一份消息记录，工具节点会把报价写成工具消息。
    builder = StateGraph(MessagesState)
    builder.add_node("model", call_model)
    builder.add_node("tools", ToolNode(tools))

    # 3、模型发出工具请求就去查价，工具执行完回到模型。模型直接作答就结束。
    builder.add_edge(START, "model")
    builder.add_conditional_edges("model", tools_condition)
    builder.add_edge("tools", "model")
    return builder.compile()


def demo_ice_cream_shop() -> None:
    """导出 PNG 流程图，展示翻译和查价各自经过的节点及节点返回的消息。"""
    # 1、图中包含所有分支，方便对照每个问题实际走过的路径。
    graph = build_graph()
    diagram = graph.get_graph()
    # print(diagram.draw_mermaid())  # 将输出粘贴到 Markdown 的 mermaid 代码块即可预览。
    diagram.draw_mermaid_png(output_file_path="ice_cream_graph.png")  # 默认联网渲染，图片保存在当前工作目录。

    # 2、两个问题共用一张图和同一条店规，每次提问都从新的消息记录开始。
    shop_rule = (
        "你是冰淇淋店的点单助手。翻译问题直接回答。"
        "询问草莓冰淇淋价格或预算是否足够时，先用收银工具查询总价。"
        "收到工具报价后直接根据报价回答。"
    )
    for question in ("草莓用英语怎么说？", "10 元够买两球草莓冰淇淋吗？"):
        print(f"\n顾客：{question}")
        messages = [
            {"role": "system", "content": shop_rule},
            {"role": "user", "content": question},
        ]
        # 3、updates 按节点返回新增消息，可以看出工具报价是在什么时候加入的。
        for update in graph.stream({"messages": messages}, stream_mode="updates"):
            for node, change in update.items():
                print(f"经过节点：{node}")
                for message in change["messages"]:
                    message.pretty_print()


if __name__ == "__main__":
    demo_ice_cream_shop()
