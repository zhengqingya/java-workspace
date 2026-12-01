# LangGraph 快速入门

- [LangGraph 官方快速入门](https://docs.langchain.com/oss/python/langgraph/quickstart)
- [章节代码](../examples/11_langgraph.py)

这篇用冰淇淋店的 AI 点单助手，带你学会用 LangGraph 把两条回答路径连成一张图。顾客问“草莓用英语怎么说？”，模型直接回答就结束。顾客问“10 元够买两球草莓冰淇淋吗？”，模型要先请收银工具查价，拿到报价再回答。

### 1、环境准备

#### 1.1、模型配置

沿用项目的 Python 环境，在根目录的 `.env` 中填写以下三项。所选模型需支持工具调用。

```dotenv
DEEPSEEK_API_KEY=替换为自己的密钥
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=替换为可用的模型名称
```

#### 1.2、初始化模型

在项目根目录打开一个 Python 会话，依次执行本文的 Python 片段。完整脚本在 `create_model()` 中使用相同的配置。

```python
import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

# 加载项目的 .env 配置。
load_dotenv(override=True)
model = init_chat_model(
    model=os.environ["DEEPSEEK_MODEL"],
    model_provider="deepseek",
    api_key=os.environ["DEEPSEEK_API_KEY"],
    api_base=os.environ["DEEPSEEK_BASE_URL"],
    extra_body={"thinking": {"type": "disabled"}},  # 工具示例使用非思考模式。
    temperature=0.2,  # 值越低越确定/保守，值越高越随机/有创意。
    timeout=30,  # 请求超时设为 30 秒。
    max_retries=2,  # 遇到超时等临时错误时，最多再试 2 次。
)
```

#### 1.3、准备收银工具

收银工具在本地按每球 4 元计算总价。`bind_tools()` 把工具的用途和参数告诉模型。等模型发出查价请求，收银工具才会执行。

```python
from langchain.tools import tool


@tool
def quote_strawberry(scoops: int) -> str:
    """查询草莓冰淇淋的总价，scoops 为购买的球数。"""
    unit_price = 4
    return f"草莓冰淇淋每球 {unit_price} 元，{scoops} 球共 {scoops * unit_price} 元。"


tools = [quote_strawberry]
model_with_tools = model.bind_tools(tools)
```

### 2、用状态、节点和边搭一张图

#### 2.1、快速理解

```text
状态（State） → 记录流程中各步骤要用的信息。
    例：先记下顾客的问题“10 元够买两球吗？”，查价后再记下工具返回的“8 元”。

节点（Node） → 负责完成一个具体步骤。
    例：收银工具节点按每球 4 元算出两球共 8 元，模型节点根据报价回答“够，还剩 2 元”。

边（Edge） → 决定当前步骤完成后，接下来走到哪里。
    例：模型请求查价，就走到收银工具。工具报完价，就回到模型。模型答完就结束。
```

```mermaid
flowchart LR
    start([开始]) --> model[模型]
    model -->|有工具请求| tools[收银工具]
    tools -->|带回报价| model
    model -->|已回答| finish([结束])
```

#### 2.2、示例

章节脚本在 `build_graph()` 里连出上图。读代码时重点看 `add_conditional_edges` 这一行，它对应图中从模型出发的两支箭头。

```python
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition


def call_model(state: MessagesState):
    """读取已有消息，返回本轮新增的回答或工具调用请求。"""
    reply = model_with_tools.invoke(state["messages"])
    return {"messages": [reply]}


# 1、两个节点共用一份消息记录，工具节点会把报价写成工具消息。
builder = StateGraph(MessagesState)
builder.add_node("model", call_model)
builder.add_node("tools", ToolNode(tools))

# 2、模型发出工具请求就去查价，工具执行完回到模型。模型直接作答就结束。
builder.add_edge(START, "model")
builder.add_conditional_edges("model", tools_condition)
builder.add_edge("tools", "model")
graph = builder.compile()
diagram = graph.get_graph()
# print(diagram.draw_mermaid())  # 将输出粘贴到 Markdown 的 mermaid 代码块即可预览。
diagram.draw_mermaid_png(output_file_path="ice_cream_graph.png")  # 默认联网渲染，图片保存在当前工作目录。
```

`tools_condition` 只看模型最新的消息。
消息里有工具调用请求，就走到 `tools` 节点执行工具。
模型直接给出答案时，这次流程就结束。
工具报完价后，固定的 `tools → model` 边会让模型读到这条新消息。

### 3、对照两种问题的执行路径

#### 3.1、快速理解

两位顾客共用一张流程图，各有一份消息记录。
问草莓的英文，模型可以直接答。
问“10 元够不够”，模型第一次开口是为了查价，第二次才拿着报价回答顾客。

#### 3.2、示例

沿用上一步建好的 `graph`，用同一条店规分别提问。观察“经过节点”，可以看到每条消息是模型写的，还是工具返回的。

```python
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
    # updates 按节点返回新增消息，可以看出工具报价是在什么时候加入的。
    for update in graph.stream({"messages": messages}, stream_mode="updates"):
        for node, change in update.items():
            print(f"经过节点：{node}")
            for message in change["messages"]:
                message.pretty_print()
```

| 顾客的问题 | 典型执行路径 | 重点看哪条消息 |
| --- | --- | --- |
| 草莓用英语怎么说？ | `model` | 模型直接回答“strawberry”，这一问结束。 |
| 10 元够买两球草莓冰淇淋吗？ | `model → tools → model` | 模型先请求 `quote_strawberry(scoops=2)`。工具报出“2 球共 8 元”，模型据此回答“够，还剩 2 元”。 |
