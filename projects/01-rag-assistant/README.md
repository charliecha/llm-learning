# 01-rag-assistant

第 2 周版本的个人知识库助手。

相比 `01-rag-assistant-basic`，这个版本重点补强三件事：

- 更稳一点的切分策略
- 更清晰的引用来源输出
- 更方便手工评测回答质量

## 现在支持什么

- 递归加载 `data/` 下的 `.md` 和 `.txt`
- 按段落和标题做更自然的文本切分
- 检索时综合问题词、标题词和文件名做打分
- 输出检索来源列表
- 回答时要求模型引用 `[S1] [S2]` 这类来源标记

## 目录结构

```text
projects/01-rag-assistant/
  data/
  evaluation/
  .env.example
  rag_cli.py
  README.md
  requirements.txt
```

## 准备环境

```bash
cd projects/01-rag-assistant
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

`.env` 示例：

```env
OPENAI_API_KEY=your_key
OPENAI_MODEL=MiniMax-M2.7
OPENAI_BASE_URL=https://api.minimaxi.com/v1
```

## 使用方式

把你的资料放进 `data/`，然后运行：

```bash
python rag_cli.py "RAG 为什么能减少幻觉？"
```

也可以直接复用第 1 周的资料目录：

```bash
python rag_cli.py "RAG 为什么能减少幻觉？" --data-dir ../01-rag-assistant-basic/data
```

常用参数：

```bash
python rag_cli.py "问题" --top-k 4
python rag_cli.py "问题" --chunk-size 900
python rag_cli.py "问题" --retrieval-only
python rag_cli.py "问题" --show-all-sources
```

## 建议测试方式

先用 `--retrieval-only` 看检索结果，再决定是否调用模型：

```bash
python rag_cli.py "chunk size 太大有什么问题？" --retrieval-only
```

评测问题模板见：

- `evaluation/test-questions.md`

复盘记录见：

- `../../notes/02-rag-review.md`

