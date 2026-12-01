# LangChain + LangGraph 快速入门

- [LangChain文档](https://docs.langchain.com)
- 【推荐看】[黑马 2026最新版LangChain+LangGraph开发实战（B站）](https://www.bilibili.com/video/BV178w1z7EHQ)
- [尚硅谷 2026 LangChain 教程（B站）](https://www.bilibili.com/video/BV1rv7A6oEeP)

适用版本：`langchain==1.5.2`、`langgraph==1.2.24`。

### 1、项目总览

![在冰淇淋店学 LangChain 和 LangGraph。翻译直接问模型，拼口味先查店规。问 10 元够不够买两球时，LangGraph 的执行路径是模型请求查价 → 收银工具报 8 元 → 模型回答。](docs/plantuml/images/project-overview.png)

[PlantUML 源码](docs/plantuml/project-overview.puml)

### 2、目录定义

```text
langchain-langgraph-quickstart/
├── README.md                        # 项目说明
├── docs/                            # 精简学习文档
│   ├── 01-LangChain概述.md          # 核心概念与环境准备
│   ├── 02-模型的创建与调用.md       # 模型接入与调用方式
│   ├── 03-LangSmith.md              # 调用追踪与问题排查
│   ├── 04-消息与提示词模板.md       # 消息、聊天历史与提示词
│   ├── 05-Tools工具.md              # 工具定义与调用流程
│   ├── 06-结构化输出.md             # 结果格式定义与解析
│   ├── 07-Agent智能体.md            # 自动调用工具与生成结果
│   ├── 08-中间件.md                 # 调用限制、重试与日志
│   ├── 09-上下文与记忆.md           # 上下文、短期与长期记忆
│   ├── 10-RAG知识库问答.md          # 资料检索与知识库问答
│   ├── 11-LangGraph快速入门.md      # 状态、节点与条件分支
│   └── plantuml/                    # 项目总览图源码及图片（images/）
├── examples/                        # 编号与文档对应，每章独立运行
│   ├── 02_models.py                 # 模型创建、调用及不同服务商接入
│   ├── 03_langsmith.py              # 调用追踪
│   ├── 04_messages_prompts.py       # 消息、聊天历史、提示词模板
│   ├── 05_tools.py                  # 工具定义与调用过程
│   ├── 06_structured_output.py      # Pydantic、结构化输出与解析
│   ├── 07_agents.py                 # Agent 工具调用、结构化结果与流式输出
│   ├── 08_middleware.py             # 调用限制、工具重试、自定义中间件
│   ├── 09_memory.py                 # 上下文、短期记忆、摘要、长期记忆
│   ├── 10_rag.py                    # 文档、切分、向量化、检索、回答
│   └── 11_langgraph.py              # 点单助手直接回答或调用工具查价
├── .env                             # 本机模型配置与密钥
└── requirements.txt                 # 项目直接依赖及版本
```

### 3、学习目录

每章可单独学习：填写本章需要的 `.env` 配置，再运行对应脚本。文档中的代码块按本篇顺序执行。

| 章节文档 | 对应代码 |
| --- | --- |
| [01 LangChain 概述](docs/01-LangChain概述.md) | 概念与环境准备 |
| [02 模型的创建与调用](docs/02-模型的创建与调用.md) | [02_models.py](examples/02_models.py) |
| [03 LangSmith](docs/03-LangSmith.md) | [03_langsmith.py](examples/03_langsmith.py) |
| [04 消息与提示词模板](docs/04-消息与提示词模板.md) | [04_messages_prompts.py](examples/04_messages_prompts.py) |
| [05 Tools 工具](docs/05-Tools工具.md) | [05_tools.py](examples/05_tools.py) |
| [06 结构化输出](docs/06-结构化输出.md) | [06_structured_output.py](examples/06_structured_output.py) |
| [07 Agent 智能体](docs/07-Agent智能体.md) | [07_agents.py](examples/07_agents.py) |
| [08 中间件](docs/08-中间件.md) | [08_middleware.py](examples/08_middleware.py) |
| [09 上下文与记忆](docs/09-上下文与记忆.md) | [09_memory.py](examples/09_memory.py) |
| [10 RAG 知识库问答](docs/10-RAG知识库问答.md) | [10_rag.py](examples/10_rag.py) |
| [11 LangGraph 快速入门](docs/11-LangGraph快速入门.md) | [11_langgraph.py](examples/11_langgraph.py) |

安装依赖、配置根目录 `.env` 后，在项目根目录运行，例如：

```bash
python examples/02_models.py
```
