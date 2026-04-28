# llm-learning

一个面向实践的大模型学习仓库。

当前路线见 [大模型学习计划.md](大模型学习计划.md)。

## 学习目标

这份仓库按照“先应用、再 Agent、再训练链路”的顺序推进，目标是逐步完成：

- 一个可运行的 RAG 知识库助手
- 一个带工具调用和多步骤执行能力的 Agent
- 若干专题实验：LoRA、Prompt 评测、安全、多模态或 GUI Agent
- 一个对 nanochat 训练链路的最小复现与理解

## 目录

```text
notes/        学习笔记与每周复盘
projects/     阶段项目
experiments/  专题实验
resources/    学习资料与外部资源索引
```

## 当前进度

当前已完成第 0 周准备阶段：

- [x] 建立学习仓库和目录结构
- [x] 导入 12 周学习计划
- [x] 完成最小 API 调用项目：`projects/00-api-smoke-test`
- [x] 完成第一篇学习笔记：`notes/00-why-llm.md`
- [x] 完成第 0 周复盘：`notes/00-week-review.md`

当前 API 配置：

- Provider：MiniMax OpenAI 兼容接口
- Base URL：`https://api.minimaxi.com/v1`
- Model：`MiniMax-M2.7`

## 快速开始

进入第 0 周 smoke test 项目目录：

```bash
cd projects/00-api-smoke-test
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python smoke_test.py
```

如果使用的是兼容 OpenAI API 的其他服务，只需要在 `.env` 中替换：

- `OPENAI_API_KEY`
- `OPENAI_BASE_URL`
- `OPENAI_MODEL`

## 学习记录

- 学习计划：[大模型学习计划.md](大模型学习计划.md)
- 第 0 周笔记：[notes/00-why-llm.md](notes/00-why-llm.md)
- 第 0 周复盘：[notes/00-week-review.md](notes/00-week-review.md)

## 下一步

下一阶段将进入第 1 周，开始学习 RAG 基本链路，并搭建最小知识库问答 demo。
