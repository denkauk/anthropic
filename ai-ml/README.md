# AI/ML 

Four small, runnable projects covering the main parts of practical AI/ML work.

| # | Project | What it shows | Needs API key / GPU |
|---|---------|---------------|---------------------|
| 1 | [classic-ml](01-classic-ml) | Training, comparing and evaluating classical ML models (scikit-learn) | No |
| 2 | [finetune-text](02-finetune-text) | Fine-tuning a transformer (DistilBERT) for text classification | GPU optional |
| 3 | [rag-bot](03-rag-bot) | Retrieval-augmented generation over your own documents | Key optional |
| 4 | [llm-eval](04-llm-eval) | Automated test harness and metrics for LLM answers | Key optional |

## Quick start
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
cd 01-classic-ml && pip install -r requirements.txt && python train.py
```
Each folder has its own README and `requirements.txt`.

## Secrets
Keys live in `.env` (git-ignored). Copy `.env.example` to `.env`. Never commit real keys.

