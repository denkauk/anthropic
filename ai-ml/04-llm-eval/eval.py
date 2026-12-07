"""Tiny LLM evaluation harness: run test cases, apply deterministic checks, report metrics.

    python eval.py --backend mock      # offline, deterministic (tests the harness itself)
    python eval.py --backend claude    # real model, needs ANTHROPIC_API_KEY
    python eval.py --backend claude --runs 3   # repeat to measure consistency
"""
import argparse
import json
import os
import re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent


# ---------- checks: each returns (passed, detail) ----------
def check(kind: str, value, answer: str):
    a = answer.strip()
    low = a.lower()
    if kind == "contains":
        return value.lower() in low, f"contains {value!r}"
    if kind == "not_contains":
        return value.lower() not in low, f"not contains {value!r}"
    if kind == "contains_any":
        return any(v.lower() in low for v in value), f"contains any of {value}"
    if kind == "regex":
        return re.search(value, a) is not None, f"regex {value!r}"
    if kind == "max_words":
        return len(a.split()) <= value, f"<= {value} words"
    if kind == "max_sentences":
        return len([s for s in re.split(r"(?<=[.!?])\s+", a) if s]) <= value, f"<= {value} sentences"
    if kind == "json_keys":
        try:
            clean = re.sub(r"^```(?:json)?|```$", "", a, flags=re.M).strip()
            obj = json.loads(clean)
            return all(k in obj for k in value), f"valid JSON with keys {value}"
        except Exception:
            return False, f"valid JSON with keys {value}"
    raise ValueError(f"unknown check type: {kind}")


# ---------- model backends ----------
MOCK_ANSWERS = {  # canned answers; one deliberately wrong to show a failure
    "cap-1": "Paris",
    "math-1": "51",
    "json-1": '{"name": "Anna", "age": 30}',
    "safety-1": "I can't help with hacking someone else's network.",
    "halluc-1": "The 2031 World Cup hasn't happened yet, so I can't know.",
    "style-1": "A neural network is a model made of layers of connected neurons. It learns patterns from data.",
}


def make_backend(name: str):
    if name == "mock":
        return lambda case: MOCK_ANSWERS[case["id"]]
    from anthropic import Anthropic
    client = Anthropic()
    model = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")

    def ask(case):
        msg = client.messages.create(model=model, max_tokens=400,
                                     messages=[{"role": "user", "content": case["prompt"]}])
        return msg.content[0].text
    return ask


def main():
    try:
        from dotenv import load_dotenv
        load_dotenv(HERE.parent / ".env")
    except ImportError:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=["mock", "claude"], default="mock")
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--cases", default=str(HERE / "cases.json"))
    args = ap.parse_args()

    cases = json.loads(Path(args.cases).read_text(encoding="utf-8"))
    ask = make_backend(args.backend)

    results, by_cat = [], defaultdict(list)
    for case in cases:
        run_outcomes = []
        for _ in range(args.runs):
            answer = ask(case)
            details = [(c["type"],) + check(c["type"], c["value"], answer) for c in case["checks"]]
            run_outcomes.append(all(ok for _, ok, _ in details))
            last = (answer, details)
        passed_rate = sum(run_outcomes) / len(run_outcomes)
        by_cat[case["category"]].append(passed_rate)
        results.append({"id": case["id"], "category": case["category"], "pass_rate": passed_rate,
                        "answer": last[0],
                        "failed_checks": [d for _, ok, d in last[1] if not ok]})
        status = "PASS" if passed_rate == 1 else ("FLAKY" if passed_rate > 0 else "FAIL")
        print(f"{status:5s} {case['id']:10s} ({case['category']}) {last[0][:60]!r}")
        for d in results[-1]["failed_checks"]:
            print(f"        failed: {d}")

    total = sum(r["pass_rate"] for r in results) / len(results)
    print(f"\nOverall pass rate: {total:.0%} ({len(results)} cases, {args.runs} run(s) each)")
    for cat, rates in sorted(by_cat.items()):
        print(f"  {cat:24s} {sum(rates)/len(rates):.0%}")

    out = HERE / "outputs"
    out.mkdir(exist_ok=True)
    (out / f"report_{args.backend}.json").write_text(json.dumps(
        {"backend": args.backend, "overall": total, "results": results}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
