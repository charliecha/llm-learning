# 第 0 周复盘：环境与学习仓库

## 本周完成

- 创建了学习仓库 `llm-learning`
- 建立了固定目录结构：`notes/`、`projects/`、`experiments/`、`resources/`
- 导入了 12 周学习计划
- 完成了最小 API 调用项目 `projects/00-api-smoke-test`
- 成功通过 MiniMax OpenAI 兼容接口完成一次模型对话

## 跑通的代码

- `projects/00-api-smoke-test/smoke_test.py`

当前配置：

- API Provider：MiniMax
- Base URL：`https://api.minimaxi.com/v1`
- Model：`MiniMax-M2.7`
- SDK：`openai`

## 遇到的问题

- 初次运行时返回认证失败，看起来像是 `.env` 配置不对
- 实际排查后发现，当前 shell 中已有全局 `OPENAI_API_KEY` 和 `OPENAI_BASE_URL`
- `python-dotenv` 默认不会覆盖已有环境变量，导致脚本实际读取的是旧配置
- 旧配置来自 `~/.zshenv`，而不是当前项目目录

## 关键概念

- API key：访问模型服务的身份凭证
- Base URL：模型服务接口地址
- Model：本次请求调用的具体模型
- `.env`：项目本地配置文件
- shell 环境变量：会影响当前终端及其子进程的全局变量

## 失败案例

- 失败案例 1：脚本命中了旧的 `OPENAI_BASE_URL=https://api.r9s.ai/v1`
- 失败案例 2：脚本使用了旧的 `OPENAI_API_KEY`，返回 token 不可用
- 失败案例 3：修改 `~/.zshenv` 后，当前终端进程里的旧变量仍然继续生效

## 修正动作

- 将 `smoke_test.py` 改为 `load_dotenv(override=True)`，优先使用项目 `.env`
- 将 `~/.zshenv` 中旧的 `OPENAI_API_KEY` 和 `OPENAI_BASE_URL` 注释掉
- 使用项目级 `.env` 管理当前学习仓库的模型配置

## 下周计划

- 开始第 1 周：LLM Universe 入门
- 学习 RAG 基本链路：加载、切分、Embedding、检索、生成
- 先跑通一个最小知识库问答 demo
- 准备第一批可用于 RAG 的个人资料
