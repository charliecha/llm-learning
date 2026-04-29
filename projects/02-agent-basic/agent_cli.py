import argparse
import ast
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from openai import APIConnectionError, AuthenticationError, OpenAI


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_knowledge_base",
            "description": "Search local study materials and return relevant passages.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "top_k": {"type": "integer", "default": 3},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Evaluate a simple arithmetic expression.",
            "parameters": {
                "type": "object",
                "properties": {"expression": {"type": "string"}},
                "required": ["expression"],
            },
        },
    },
]


@dataclass
class Chunk:
    source: str
    chunk_id: int
    title: str
    text: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Minimal tool-calling agent")
    parser.add_argument("task", help="Task for the agent")
    parser.add_argument(
        "--data-dir",
        default="../01-rag-assistant-basic/data",
        help="Knowledge base directory",
    )
    parser.add_argument("--top-k", type=int, default=3, help="Default retrieval count")
    parser.add_argument("--max-steps", type=int, default=4, help="Max tool-call turns")
    return parser.parse_args()


def load_client() -> OpenAI:
    load_dotenv(override=True)
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    base_url = os.getenv("OPENAI_BASE_URL")
    if not api_key:
        raise SystemExit("Missing OPENAI_API_KEY in local .env.")

    client_kwargs = {"api_key": api_key}
    if base_url:
        client_kwargs["base_url"] = base_url
    client = OpenAI(**client_kwargs)
    client._default_model = model
    return client


def read_documents(data_dir: Path) -> list[tuple[str, str]]:
    docs: list[tuple[str, str]] = []
    for path in sorted(data_dir.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".md", ".txt"}:
            continue
        text = path.read_text(encoding="utf-8")
        if text.strip():
            docs.append((str(path.relative_to(data_dir)), text))
    return docs


def extract_title(text: str, fallback: str) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("#"):
            return stripped.lstrip("#").strip()
        return stripped[:80]
    return fallback


def split_paragraphs(text: str) -> list[str]:
    blocks = re.split(r"\n\s*\n", text)
    return [re.sub(r"\s+", " ", block).strip() for block in blocks if block.strip()]


def chunk_document(source: str, text: str, chunk_size: int = 900) -> list[Chunk]:
    title = extract_title(text, source)
    paragraphs = split_paragraphs(text)
    chunks: list[Chunk] = []
    current_parts: list[str] = []
    current_length = 0

    for paragraph in paragraphs:
        if current_parts and current_length + len(paragraph) + 1 > chunk_size:
            chunks.append(
                Chunk(
                    source=source,
                    chunk_id=len(chunks) + 1,
                    title=title,
                    text="\n\n".join(current_parts),
                )
            )
            current_parts = current_parts[-1:]
            current_length = sum(len(part) for part in current_parts)

        current_parts.append(paragraph)
        current_length += len(paragraph) + 1

    if current_parts:
        chunks.append(
            Chunk(
                source=source,
                chunk_id=len(chunks) + 1,
                title=title,
                text="\n\n".join(current_parts),
            )
        )

    return chunks


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z0-9_\u4e00-\u9fff]+", text.lower())


def score_chunk(query: str, chunk: Chunk) -> int:
    query_tokens = tokenize(query)
    content_tokens = tokenize(chunk.text)
    title_tokens = set(tokenize(chunk.title))
    source_tokens = set(tokenize(chunk.source))
    if not query_tokens:
        return 0

    content_freq: dict[str, int] = {}
    for token in content_tokens:
        content_freq[token] = content_freq.get(token, 0) + 1

    score = 0
    for token in query_tokens:
        score += content_freq.get(token, 0)
        if token in title_tokens:
            score += 3
        if token in source_tokens:
            score += 2
    return score


def build_kb_chunks(data_dir: Path) -> list[Chunk]:
    chunks: list[Chunk] = []
    for source, text in read_documents(data_dir):
        chunks.extend(chunk_document(source, text))
    return chunks


def search_knowledge_base(data_dir: Path, query: str, top_k: int = 3) -> dict:
    chunks = build_kb_chunks(data_dir)
    ranked = sorted(
        [(score_chunk(query, chunk), chunk) for chunk in chunks],
        key=lambda item: item[0],
        reverse=True,
    )
    selected = [item for item in ranked if item[0] > 0][:top_k]
    results = []
    for score, chunk in selected:
        results.append(
            {
                "score": score,
                "title": chunk.title,
                "source": chunk.source,
                "chunk_id": chunk.chunk_id,
                "text": chunk.text[:500],
            }
        )
    return {"query": query, "results": results}


class SafeEval(ast.NodeVisitor):
    allowed_nodes = (
        ast.Expression,
        ast.BinOp,
        ast.UnaryOp,
        ast.Add,
        ast.Sub,
        ast.Mult,
        ast.Div,
        ast.FloorDiv,
        ast.Mod,
        ast.Pow,
        ast.USub,
        ast.UAdd,
        ast.Constant,
        ast.Load,
    )

    def visit(self, node):
        if not isinstance(node, self.allowed_nodes):
            raise ValueError(f"Unsupported expression: {type(node).__name__}")
        return super().visit(node)


def calculator(expression: str) -> dict:
    tree = ast.parse(expression, mode="eval")
    SafeEval().visit(tree)
    result = eval(compile(tree, "<calculator>", "eval"), {"__builtins__": {}}, {})
    return {"expression": expression, "result": result}


def run_tool(name: str, arguments: dict, data_dir: Path, default_top_k: int) -> dict:
    if name == "search_knowledge_base":
        return search_knowledge_base(
            data_dir=data_dir,
            query=arguments["query"],
            top_k=arguments.get("top_k", default_top_k),
        )
    if name == "calculator":
        return calculator(arguments["expression"])
    raise ValueError(f"Unknown tool: {name}")


def print_tool_trace(name: str, arguments: dict, output: dict) -> None:
    print(f"Tool call: {name}")
    print(json.dumps(arguments, ensure_ascii=False, indent=2))
    print("Tool result:")
    print(json.dumps(output, ensure_ascii=False, indent=2))
    print()


def strip_think_blocks(text: str) -> str:
    cleaned = re.sub(r"<think>.*?</think>\s*", "", text, flags=re.DOTALL)
    return cleaned.strip()


def main() -> None:
    args = parse_args()
    data_dir = Path(args.data_dir)
    if not data_dir.exists():
        raise SystemExit(f"Data directory not found: {data_dir}")

    client = load_client()
    model = getattr(client, "_default_model")
    messages = [
        {
            "role": "system",
            "content": (
                "你是一个最小学习 Agent。"
                "如果需要事实依据，请优先调用 search_knowledge_base。"
                "如果需要算术计算，请调用 calculator。"
                "当工具结果足够后，再给出最终答案。"
                "不要输出思考过程、<think> 标签或隐藏推理内容。"
            ),
        },
        {"role": "user", "content": args.task},
    ]

    for step in range(args.max_steps):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
                temperature=0.2,
            )
        except AuthenticationError as exc:
            raise SystemExit("Authentication failed. Check your local .env values.") from exc
        except APIConnectionError as exc:
            raise SystemExit("Connection failed. Check OPENAI_BASE_URL and network.") from exc

        message = response.choices[0].message

        if not getattr(message, "tool_calls", None):
            print("Final answer:\n")
            print(strip_think_blocks(message.content or ""))
            return

        messages.append(message)

        for tool_call in message.tool_calls:
            arguments = json.loads(tool_call.function.arguments or "{}")
            output = run_tool(
                name=tool_call.function.name,
                arguments=arguments,
                data_dir=data_dir,
                default_top_k=args.top_k,
            )
            print_tool_trace(tool_call.function.name, arguments, output)
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(output, ensure_ascii=False),
                }
            )

    raise SystemExit("Max steps reached before the agent produced a final answer.")


if __name__ == "__main__":
    main()
