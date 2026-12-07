# 04 - LLM evaluation harness

A small framework that tests LLM answers automatically instead of by eye.

- **Test cases** in `cases.json`: prompt + category + list of checks.
- **Deterministic checks**: `contains`, `not_contains`, `contains_any`, `regex`,
  `max_words`, `max_sentences`, `json_keys`.
- **Backends**: `mock` (offline, to test the harness itself) and `claude` (real API).
- **Metrics**: pass rate overall and per category (facts, format, safety, hallucination, ...);
  `--runs N` repeats each case to expose flaky (inconsistent) behaviour.
- Report saved to `outputs/report_<backend>.json`.

## Run
```bash
pip install -r requirements.txt
python eval.py --backend mock
cp ../.env.example ../.env       # add ANTHROPIC_API_KEY
python eval.py --backend claude --runs 3
```

## Why this matters
Prompt or model changes can silently break behaviour. A regression suite like this
lets you compare prompts/models with numbers ("pass rate 83% -> 100%") rather than opinions.


