# 01-rag-assistant-basic

第 1 周最小 RAG 知识库问答 demo。

这个版本优先打通完整链路：

- 文档加载
- 文档切分
- 检索
- 生成

为了先把流程跑通，当前检索使用轻量的关键词重叠打分，而不是向量 embedding。等第 1 周概念熟悉后，可以再升级到 embedding + 向量库版本。

## 文件结构

```text
projects/01-rag-assistant-basic/
  data/                知识库原始资料
  .env.example         环境变量示例
  rag_cli.py           命令行问答脚本
  README.md
  requirements.txt
```

## 准备环境

```bash
cd projects/01-rag-assistant-basic
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

`.env` 中填入你当前可用的模型配置，例如：

```env
OPENAI_API_KEY=your_key
OPENAI_MODEL=MiniMax-M2.7
OPENAI_BASE_URL=https://api.minimaxi.com/v1
```

## 使用方式

先把 Markdown 或文本资料放进 `data/` 目录，然后运行：

```bash
python rag_cli.py "RAG 为什么能减少幻觉？"
```

常用参数：

```bash
python rag_cli.py "问题" --top-k 4
python rag_cli.py "问题" --chunk-size 500 --chunk-overlap 80
python rag_cli.py "问题" --retrieval-only
```

## 当前已覆盖的概念

- 文档加载：从 `data/` 递归读取 `.md` 和 `.txt`
- 文档切分：按固定字符窗口切块
- 检索：按 query 和 chunk 的关键词重叠打分
- 生成：把 top-k chunk 拼进提示词，让模型基于上下文回答

## 下一步升级方向

- 使用 embedding 替代关键词检索
- 引入向量库存储 chunk 向量
- 给回答增加更稳定的引用格式
- 记录失败案例并分析检索质量

