# 00-api-smoke-test

第 0 周最小 API 调用脚本。

## 环境变量

创建 `.env` 文件，或在 shell 中设置：

```bash
export OPENAI_API_KEY="你的 API key"
export OPENAI_MODEL="gpt-4.1-mini"
```

如果使用兼容 OpenAI API 的服务，可以额外设置：

```bash
export OPENAI_BASE_URL="https://api.openai.com/v1"
```

## 安装依赖

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## 运行

```bash
python smoke_test.py
```

