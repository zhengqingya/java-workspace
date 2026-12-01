# LangSmith

- [LangSmith 控制台](https://smith.langchain.com/)
- [追踪入门文档](https://docs.langchain.com/langsmith/observability-quickstart)
- [章节代码](../examples/03_langsmith.py)

### 1、快速理解

LangSmith 记录模型输入、输出、耗时和 Token 用量，方便排查问题；按需开启即可。

### 2、示例

在项目根目录运行，先填写 `.env`：

```dotenv
DEEPSEEK_API_KEY=替换为自己的密钥
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=替换为可用的模型名称

LANGSMITH_TRACING=true
LANGSMITH_API_KEY=替换为自己的LangSmith密钥
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
LANGSMITH_PROJECT=langchain-zq
```

```python
import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv(override=True)
model = init_chat_model(
    model=os.environ["DEEPSEEK_MODEL"],
    model_provider="deepseek",
    api_key=os.environ["DEEPSEEK_API_KEY"],
    api_base=os.environ["DEEPSEEK_BASE_URL"],
)

# 开启 tracing 后，本次输入、输出等调用信息会上传到 LangSmith。
response = model.invoke(
    "用一句话介绍 LangChain。",
    config={"run_name": "入门问答"},
)
print(response.content)
```

打开 LangSmith 控制台，进入 `langchain-zq` 项目查看记录。
