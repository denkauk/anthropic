"""Minimal RAG pipeline: chunk -> index (TF-IDF) -> retrieve -> generate with Claude.

    python rag.py "How do I create a virtual environment?"
    python rag.py --eval            # retrieval hit@k on a small labelled set

Without ANTHROPIC_API_KEY it prints the retrieved passages (retrieval-only mode).
"""
import argparse
import os
import re
from dataclasses import dataclass
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DOCS_DIR = Path(__file__).parent / "docs"


@dataclass
class Chunk:
    source: str
    text: str


def load_chunks(docs_dir: Path = DOCS_DIR, max_chars: int = 500) -> list[Chunk]:
    """Split each markdown file into paragraph-based chunks of at most ~max_chars,
    prefixing each chunk with its document title so it stays self-explanatory."""
    chunks = []
    for path in sorted(docs_dir.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        title = text.splitlines()[0].lstrip("# ").strip()
        buf = ""
        for para in re.split(r"\n\s*\n", text):
            para = para.strip()
            if not para or para.startswith("# "):
                continue
            if len(buf) + len(para) > max_chars and buf:
                chunks.append(Chunk(path.name, f"{title}: {buf}"))
                buf = ""
            buf = f"{buf}\n{para}".strip()
        if buf:
            chunks.append(Chunk(path.name, f"{title}: {buf}"))
    return chunks


class Retriever:
    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
        self.matrix = self.vec.fit_transform([c.text for c in chunks])

    def search(self, query: str, k: int = 3) -> list[tuple[Chunk, float]]:
        sims = cosine_similarity(self.vec.transform([query]), self.matrix)[0]
        top = sims.argsort()[::-1][:k]
        return [(self.chunks[i], float(sims[i])) for i in top if sims[i] > 0]


def build_prompt(question: str, hits) -> str:
    context = "\n\n".join(f"[{i+1}] (source: {c.source})\n{c.text}" for i, (c, _) in enumerate(hits))
    return (
        "Answer the question using ONLY the context below. Cite sources like [1]. "
        "If the context does not contain the answer, say you don't know.\n\n"
        f"<context>\n{context}\n</context>\n\nQuestion: {question}"
    )


def generate(prompt: str) -> str:
    from anthropic import Anthropic  # lazy import: retrieval works without the SDK
    client = Anthropic()
    msg = client.messages.create(
        model=os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5"),
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}],
    )
    return msg.content[0].text


EVAL_SET = [
    ("How do I create a virtual environment?", "python_environments.md"),
    ("What should I do if I pushed an API key to GitHub?", "python_environments.md"),
    ("What does recall measure?", "ml_metrics.md"),
    ("Why is accuracy misleading?", "ml_metrics.md"),
    ("How do I publish my repository to GitHub?", "git_basics.md"),
    ("What should a README contain?", "git_basics.md"),
]


def evaluate(retriever: Retriever, k: int = 3):
    hits_at_k = 0
    for q, expected in EVAL_SET:
        got = [c.source for c, _ in retriever.search(q, k)]
        ok = expected in got
        hits_at_k += ok
        print(f"{'OK ' if ok else 'MISS'} {q!r} -> {got}")
    print(f"\nhit@{k} = {hits_at_k}/{len(EVAL_SET)}")


def main():
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("question", nargs="?")
    ap.add_argument("-k", type=int, default=3)
    ap.add_argument("--eval", action="store_true")
    args = ap.parse_args()

    retriever = Retriever(load_chunks())
    if args.eval:
        return evaluate(retriever, args.k)
    if not args.question:
        ap.error("provide a question or --eval")

    hits = retriever.search(args.question, args.k)
    if not hits:
        return print("No relevant passages found.")
    if os.getenv("ANTHROPIC_API_KEY"):
        print(generate(build_prompt(args.question, hits)))
        print("\nSources:", ", ".join(sorted({c.source for c, _ in hits})))
    else:
        print("(retrieval-only mode: set ANTHROPIC_API_KEY to get generated answers)\n")
        for c, s in hits:
            print(f"--- {c.source} (score {s:.2f})\n{c.text}\n")


if __name__ == "__main__":
    main()
