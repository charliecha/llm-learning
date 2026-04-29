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
    title: str
    text: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Week 2 RAG assistant")
    parser.add_argument("question", help="Question to ask")
    parser.add_argument("--data-dir", default="data", help="Document directory")
    parser.add_argument("--top-k", type=int, default=4, help="How many chunks to use")
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=900,
        help="Target chunk size in characters",
    )
    parser.add_argument(
        "--retrieval-only",
        action="store_true",
        help="Only show ranked sources",
    )
    parser.add_argument(
        "--show-all-sources",
        action="store_true",
        help="Show all ranked chunks instead of only top-k",
    )
    return parser.parse_args()


def read_documents(data_dir: Path) -> list[tuple[str, str]]:
    documents: list[tuple[str, str]] = []
    for path in sorted(data_dir.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".md", ".txt"}:
            continue
        text = path.read_text(encoding="utf-8")
        if text.strip():
            documents.append((str(path.relative_to(data_dir)), text))
    return documents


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


def chunk_document(source: str, text: str, chunk_size: int) -> list[Chunk]:
    title = extract_title(text, source)
    paragraphs = split_paragraphs(text)
    chunks: list[Chunk] = []
    current_parts: list[str] = []
    current_length = 0

    for paragraph in paragraphs:
        if current_parts and current_length + len(paragraph) + 1 > chunk_size:
            chunk_text = "\n\n".join(current_parts)
            chunks.append(
                Chunk(
                    source=source,
                    chunk_id=len(chunks) + 1,
                    title=title,
                    text=chunk_text,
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


def score_chunk(question: str, chunk: Chunk) -> int:
    question_tokens = tokenize(question)
    content_tokens = tokenize(chunk.text)
    title_tokens = tokenize(chunk.title)
    source_tokens = tokenize(chunk.source)
    if not question_tokens:
        return 0

    content_freq: dict[str, int] = {}
    for token in content_tokens:
        content_freq[token] = content_freq.get(token, 0) + 1

    title_set = set(title_tokens)
    source_set = set(source_tokens)

    score = 0
    for token in question_tokens:
        score += content_freq.get(token, 0)
        if token in title_set:
            score += 3
        if token in source_set:
            score += 2

    if question.lower() in chunk.text.lower():
        score += 5
    return score


def rank_chunks(question: str, chunks: list[Chunk]) -> list[tuple[int, Chunk]]:
    scored = [(score_chunk(question, chunk), chunk) for chunk in chunks]
    ranked = sorted(scored, key=lambda item: item[0], reverse=True)
    return [item for item in ranked if item[0] > 0]


def build_prompt(question: str, retrieved: list[tuple[int, Chunk]]) -> str:
    sources = []
    for idx, (_, chunk) in enumerate(retrieved, start=1):
        sources.append(
            f"[S{idx}] title={chunk.title} source={chunk.source} chunk={chunk.chunk_id}\n"
            f"{chunk.text}"
        )

    joined_sources = "\n\n".join(sources)
    return (
        "你是一个基于知识库回答问题的助手。"
        "请只根据提供的上下文回答，不要补充上下文中没有的事实。"
        "如果资料不足，请直接说“根据当前资料无法确定”。"
        "回答中涉及事实判断时，请尽量给出 [S1] [S2] 这样的来源标记。"
        "不要输出思考过程、<think> 标签或隐藏推理内容。"
        "最后单独输出一行“Sources:”并列出你实际使用过的来源标记。\n\n"
        f"Question: {question}\n\n"
        f"Context:\n{joined_sources}"
    )


def strip_think_blocks(text: str) -> str:
    cleaned = re.sub(r"<think>.*?</think>\s*", "", text, flags=re.DOTALL)
    return cleaned.strip()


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
                {
                    "role": "system",
                    "content": (
                        "你是一个谨慎、引用清晰的 RAG 助手。"
                        "不要暴露内部推理，不要输出 <think> 标签。"
                    ),
                },
                {"role": "user", "content": build_prompt(question, retrieved)},
            ],
            temperature=0.2,
        )
    except AuthenticationError as exc:
        raise SystemExit("Authentication failed. Check your local .env values.") from exc
    except APIConnectionError as exc:
        raise SystemExit("Connection failed. Check OPENAI_BASE_URL and network.") from exc

    return strip_think_blocks(response.choices[0].message.content or "")


def print_sources(label: str, ranked: list[tuple[int, Chunk]]) -> None:
    print(f"{label}:\n")
    for idx, (score, chunk) in enumerate(ranked, start=1):
        preview = chunk.text[:220].replace("\n", " ")
        print(
            f"[S{idx}] score={score} title={chunk.title} "
            f"source={chunk.source} chunk={chunk.chunk_id}"
        )
        print(preview)
        print()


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
        chunks.extend(chunk_document(source, text, args.chunk_size))

    if not chunks:
        raise SystemExit("Documents were loaded, but no chunks were generated.")

    ranked = rank_chunks(args.question, chunks)
    if not ranked:
        raise SystemExit("No relevant chunks found. Try another question.")

    if args.show_all_sources:
        print_sources("All ranked sources", ranked)
    else:
        print_sources("Top retrieved sources", ranked[: args.top_k])

    if args.retrieval_only:
        return

    answer = call_llm(args.question, ranked[: args.top_k])
    print("Answer:\n")
    print(answer)


if __name__ == "__main__":
    main()
