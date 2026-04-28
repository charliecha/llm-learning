import argparse
import os
import re
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from openai import APIConnectionError, AuthenticationError, OpenAI


@dataclass
class Chunk:
    source: str
    chunk_id: int
    text: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Minimal RAG CLI demo")
    parser.add_argument("question", help="Question to ask the knowledge base")
    parser.add_argument("--data-dir", default="data", help="Directory containing docs")
    parser.add_argument("--top-k", type=int, default=3, help="Number of chunks to use")
    parser.add_argument(
        "--chunk-size", type=int, default=600, help="Chunk size in characters"
    )
    parser.add_argument(
        "--chunk-overlap",
        type=int,
        default=100,
        help="Chunk overlap in characters",
    )
    parser.add_argument(
        "--retrieval-only",
        action="store_true",
        help="Only show retrieved chunks without calling the model",
    )
    return parser.parse_args()


def read_documents(data_dir: Path) -> list[tuple[str, str]]:
    docs: list[tuple[str, str]] = []
    for path in sorted(data_dir.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".md", ".txt"}:
            continue
        text = path.read_text(encoding="utf-8")
        if text.strip():
            docs.append((str(path.relative_to(data_dir)), text))
    return docs


def chunk_text(source: str, text: str, chunk_size: int, chunk_overlap: int) -> list[Chunk]:
    normalized = re.sub(r"\s+", " ", text).strip()
    if not normalized:
        return []

    chunks: list[Chunk] = []
    step = max(1, chunk_size - chunk_overlap)
    for start in range(0, len(normalized), step):
        piece = normalized[start : start + chunk_size].strip()
        if not piece:
            continue
        chunks.append(Chunk(source=source, chunk_id=len(chunks) + 1, text=piece))
        if start + chunk_size >= len(normalized):
            break
    return chunks


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z0-9_\u4e00-\u9fff]+", text.lower())


def score_chunk(question: str, chunk: Chunk) -> int:
    q_tokens = tokenize(question)
    c_tokens = tokenize(chunk.text)
    if not q_tokens or not c_tokens:
        return 0

    c_freq: dict[str, int] = {}
    for token in c_tokens:
        c_freq[token] = c_freq.get(token, 0) + 1
    return sum(c_freq.get(token, 0) for token in q_tokens)


def retrieve(question: str, chunks: list[Chunk], top_k: int) -> list[tuple[int, Chunk]]:
    scored = [(score_chunk(question, chunk), chunk) for chunk in chunks]
    ranked = sorted(scored, key=lambda item: item[0], reverse=True)
    return [item for item in ranked if item[0] > 0][:top_k]


def build_prompt(question: str, retrieved: list[tuple[int, Chunk]]) -> str:
    context_parts = []
    for idx, (_, chunk) in enumerate(retrieved, start=1):
        context_parts.append(
            f"[S{idx}] source={chunk.source} chunk={chunk.chunk_id}\n{chunk.text}"
        )

    context = "\n\n".join(context_parts)
    return (
        "你是一个知识库问答助手。"
        "请严格基于提供的上下文回答。"
        "如果上下文不足以回答，就明确说“根据当前资料无法确定”。"
        "引用信息时使用 [S1] [S2] 这样的标记。\n\n"
        f"问题：{question}\n\n"
        f"上下文：\n{context}"
    )


def call_llm(question: str, retrieved: list[tuple[int, Chunk]]) -> str:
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

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "你是一个严谨的 RAG 学习助手。"},
                {"role": "user", "content": build_prompt(question, retrieved)},
            ],
            temperature=0.2,
        )
    except AuthenticationError as exc:
        raise SystemExit("Authentication failed. Check your local .env values.") from exc
    except APIConnectionError as exc:
        raise SystemExit("Connection failed. Check OPENAI_BASE_URL and network.") from exc

    content = response.choices[0].message.content
    return content or ""


def main() -> None:
    args = parse_args()
    data_dir = Path(args.data_dir)

    if not data_dir.exists():
        raise SystemExit(f"Data directory not found: {data_dir}")

    documents = read_documents(data_dir)
    if not documents:
        raise SystemExit("No documents found in the data directory.")

    chunks: list[Chunk] = []
    for source, text in documents:
        chunks.extend(
            chunk_text(
                source=source,
                text=text,
                chunk_size=args.chunk_size,
                chunk_overlap=args.chunk_overlap,
            )
        )

    if not chunks:
        raise SystemExit("Documents were loaded, but no chunks were generated.")

    retrieved = retrieve(args.question, chunks, args.top_k)
    if not retrieved:
        raise SystemExit("No relevant chunks found. Try another question or smaller chunks.")

    print("Retrieved chunks:\n")
    for idx, (score, chunk) in enumerate(retrieved, start=1):
        print(f"[S{idx}] score={score} source={chunk.source} chunk={chunk.chunk_id}")
        print(chunk.text)
        print()

    if args.retrieval_only:
        return

    answer = call_llm(args.question, retrieved)
    print("Answer:\n")
    print(answer)


if __name__ == "__main__":
    main()

