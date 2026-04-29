# 02-agent-basic

第 3 周最小 Agent 示例。

这个项目的目标不是做一个复杂 Agent，而是把“模型直接回答”升级成“模型可以决定是否调用工具，再根据工具结果继续回答”的最小闭环。

## 当前工具

- `search_knowledge_base`
  - 从本地知识库资料里检索相关 chunk
- `calculator`
  - 做简单算术计算

## 运行方式

```bash
cd projects/02-agent-basic
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

可以直接复用前面项目的 `.env`：

```bash
cp ../01-rag-assistant/.env .env
```

运行：

```bash
python agent_cli.py "先查知识库，再用一句话解释 RAG 为什么能减少幻觉"
```

也可以测试计算器：

```bash
python agent_cli.py "请帮我计算 (12 + 8) * 3"
```

## 这个项目学什么

- 什么是工具调用
- Agent 和普通 Chatbot 的区别
- 模型如何决定要不要调用工具
- 一次最小 Agent 执行轨迹长什么样

