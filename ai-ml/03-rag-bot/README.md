# 03 - RAG bot over your own documents

Retrieval-augmented generation: find the most relevant passages in local markdown files,
then ask Claude to answer **only** from them, with citations.

```
docs/*.md -> chunking -> TF-IDF index -> top-k retrieval -> prompt -> Claude -> answer + sources
```

## Run
```bash
pip install -r requirements.txt
cp ../.env.example ../.env        # add ANTHROPIC_API_KEY (optional)
python rag.py "How do I create a virtual environment?"
python rag.py --eval              # retrieval quality: hit@k on 6 labelled questions
```
Without an API key it runs in retrieval-only mode and prints the matching passages.

## Design choices
- **TF-IDF retrieval** keeps the project dependency-light and runnable offline.
  The `Retriever` class is the only thing to replace to use embeddings
  (e.g. `sentence-transformers` + FAISS/Chroma).
- The prompt forbids answers outside the context ("say you don't know"), which reduces hallucination.
- `--eval` measures retrieval separately from generation, so you can tell which part fails.

