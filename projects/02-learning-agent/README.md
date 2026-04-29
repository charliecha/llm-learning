# 02-learning-agent

第 4 周版本：学习资料整理 Agent。

这个项目在 `02-agent-basic` 的基础上继续往前走，不只是让模型决定要不要调工具，而是让它围绕一个学习主题生成更完整的结果：

- 检索相关资料
- 总结重点
- 输出学习路径
- 生成待办清单

## 当前能力

- 可以调用本地知识库检索工具
- 支持基于主题生成结构化学习结果
- 会把工具结果作为上下文回填给模型
- 支持可选的简易会话记忆文件

## 运行方式

```bash
cd projects/02-learning-agent
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

如果前面的 Agent 项目已经配置好 `.env`，可以直接复用：

```bash
cp ../02-agent-basic/.env .env
```

运行示例：

```bash
python learning_agent.py "RAG 基础"
python learning_agent.py "Agent 工具调用" --top-k 4
python learning_agent.py "RAG 基础" --memory-file memory.json
```

## 输出结构

当前 Agent 会尽量输出：

- 主题判断
- 相关资料
- 关键知识点
- 建议学习路径
- 待办清单

## 这一步在学什么

- Retrieval Tool 如何设计输入输出
- 为什么工具 schema 会直接影响模型行为
- 为什么 Agent 的输出可以从“单轮回答”升级成“多步骤结果”
- 简易短期记忆在 Agent 里怎么接入

