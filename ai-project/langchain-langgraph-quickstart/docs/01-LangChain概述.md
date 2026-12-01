# LangChain 概述

- [LangChain 官网](https://www.langchain.com/)
- [Python 文档](https://docs.langchain.com/oss/python/langchain/overview)

### 1、LangChain 解决什么问题

LangChain 把模型、提示词、工具和记忆连接起来，用于开发 AI 应用。

```text
普通问答 → 模型直接回答用户的问题。
    例：问“Python 列表是什么？”，模型回答“列表可以按顺序存放多个元素”。

工具助手 → 模型选择工具，程序执行后把结果交给模型。
    例：问“订单 A001 发货了吗？”，助手查到订单状态为“已发货”，再告诉用户。

知识库问答 → 先检索资料，再由模型根据资料回答。
    例：问“公司年假有几天？”，助手先查《年假制度》，再引用相关条款回答。
```

- `LangChain` 连接模型与工具，用于创建 Agent。
- `LangGraph` 管理执行流程和状态，支持暂停与恢复。
- `LangSmith` 追踪调用过程、耗时和 Token 用量。

### 2、环境准备

#### 2.1、快速理解

使用独立 Python 环境管理本项目的依赖；已有 `langchain1.5` 环境时，直接激活它。

#### 2.2、示例

```bash
# 查看有哪些环境
conda env list

# 创建环境；已有同名环境可跳过创建。
conda create -n langchain1.5 python=3.13.12
conda activate langchain1.5

# 在项目根目录安装依赖。
pip install -r requirements.txt

# 退出 & 删除当前旧环境及其中的包。
# conda deactivate
# conda env remove -n langchain1.5
```
