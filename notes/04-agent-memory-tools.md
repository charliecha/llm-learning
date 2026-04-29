# 第 4 周笔记：Memory、Retrieval 和工具系统

## 本周目标

- 把第 1-2 周的 RAG 知识库封装成 Agent 工具
- 理解 Retrieval Tool 的输入输出设计
- 感受短期记忆在 Agent 中的作用
- 让 Agent 的输出从单轮回答升级成多步骤结果

## 当前项目

- 项目目录：`projects/02-learning-agent`
- 当前工具：`search_knowledge_base`
- 当前输出：主题判断、相关资料、关键知识点、学习路径、待办清单

## Retrieval Tool 在做什么

- 输入：学习主题或查询语句
- 处理：从本地知识库中检索相关 chunk
- 输出：结构化来源结果，包括标题、来源、chunk 编号、内容片段

## 为什么工具 schema 很重要

- schema 决定模型知道有哪些工具可用
- schema 决定模型理解每个工具适合解决什么问题
- schema 决定模型会按什么字段构造参数
- schema 设计得越清楚，工具调用越稳定

## 短期记忆是什么

- 短期记忆是最近几轮任务和结果的上下文
- 它不是长期知识库，而是帮助模型延续当前工作状态
- 在这个项目里，短期记忆先用一个简单 JSON 文件模拟

## 当前理解

- RAG 本身可以看作一种 Retrieval Tool
- Agent 的价值不只是“会调用工具”，而是能把工具结果组织成更完整的工作产出
- Memory 会影响模型如何延续上下文，但也会引入噪声

## 从第 0 周到第 4 周的演化

```mermaid
flowchart TD
    A["第 0 周<br/>00-api-smoke-test"] --> B["第 1-2 周<br/>01-rag-assistant"]
    B --> C["第 3 周<br/>02-agent-basic"]
    C --> D["第 4 周<br/>02-learning-agent"]

    A1["用户问题"] --> A2["LLM API"]
    A2 --> A3["直接文本回答"]
    A --- A1

    B1["用户问题"] --> B2["文档加载/切分"]
    B2 --> B3["检索相关 chunk"]
    B3 --> B4["LLM 结合上下文生成"]
    B4 --> B5["带来源的回答"]
    B --- B1

    C1["用户任务"] --> C2["模型判断是否调工具"]
    C2 --> C3["tool call"]
    C3 --> C4["程序执行工具"]
    C4 --> C5["tool result 回填消息"]
    C5 --> C6["模型生成最终答案"]
    C --- C1

    D1["学习主题"] --> D2["模型先调 Retrieval Tool"]
    D2 --> D3["检索资料结果"]
    D3 --> D4["模型整理输出"]
    D4 --> D5["主题判断"]
    D4 --> D6["关键知识点"]
    D4 --> D7["学习路径"]
    D4 --> D8["待办清单"]
    D --- D1
```

可以把这条主线记成：

```text
API 调用 -> RAG -> Tool Calling Agent -> Task-oriented Agent
```

## 本周要观察的问题

- 记忆加入后，回答是否更连贯
- 记忆加入后，会不会把旧主题误带进新任务
- Retrieval Tool 输出太长时，会不会影响最终总结
- 同样的主题，工具 schema 改写后调用行为会不会变化

## 待补充

- 一次带记忆的完整运行示例
- 一次无记忆和有记忆的对比观察
- 3 个 Retrieval Tool 设计改进点
