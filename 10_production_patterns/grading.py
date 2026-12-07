"""
Пример пайплайна для тестирования промпта (prompt evals).

Что делает скрипт:
1. Берёт промпт-шаблон и набор тест-кейсов (вход + ожидаемый результат)
2. Прогоняет каждый тест-кейс через Claude API
3. Оценивает результат двумя способами:
   - code-based (exact match / string match) — быстро и дёшево
   - LLM-as-a-judge — для более гибкой/субъективной оценки
4. Считает метрики и печатает отчёт

Установка:
    pip install anthropic

Запуск:
    export ANTHROPIC_API_KEY=...
    python prompt_eval_example.py
"""

import os
import json
from dataclasses import dataclass, field
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
MODEL = "claude-sonnet-4-6"


# ---------------------------------------------------------------------------
# 1. Промпт, который тестируем
# ---------------------------------------------------------------------------

def build_prompt(review_text: str) -> str:
    """Промпт для классификации тональности отзыва."""
    return f"""Classify the sentiment of the following product review.
Respond with exactly one word: "positive", "negative", or "neutral".
Do not add any other text.

Review: {review_text}"""


# ---------------------------------------------------------------------------
# 2. Тест-кейсы (обычно их сотни, тут для примера — 6, включая edge cases)
# ---------------------------------------------------------------------------

@dataclass
class TestCase:
    input: str
    expected: str
    tags: list = field(default_factory=list)


TEST_CASES = [
    TestCase("This product changed my life, I love it!", "positive"),
    TestCase("Absolute waste of money, broke after two days.", "negative"),
    TestCase("It's fine, does what it says on the box.", "neutral"),
    TestCase("Not bad, but I've seen better for this price.", "neutral", tags=["edge_case"]),
    TestCase("I was skeptical at first but now I'm obsessed with it!", "positive", tags=["edge_case"]),
    TestCase("Terrible customer service, though the product itself works.", "negative", tags=["edge_case", "mixed_signal"]),
]


# ---------------------------------------------------------------------------
# 3a. Оценка кодом (exact match) — быстрый и надёжный способ
# ---------------------------------------------------------------------------

def grade_exact_match(output: str, expected: str) -> bool:
    return output.strip().lower() == expected.strip().lower()


# ---------------------------------------------------------------------------
# 3b. LLM-as-a-judge — для более сложных/субъективных случаев
# Полезно, когда точное совпадение строк не подходит
# (например: оценка тона, полноты ответа, стиля).
# ---------------------------------------------------------------------------

JUDGE_RUBRIC = """You are grading whether a model's sentiment classification is correct.

Input review: {input}
Expected label: {expected}
Model output: {output}

Think briefly about whether the model's output matches the expected label
in meaning (not necessarily exact wording).
Then respond with ONLY "correct" or "incorrect" on the final line."""


def grade_with_llm_judge(input_text: str, expected: str, output: str) -> bool:
    prompt = JUDGE_RUBRIC.format(input=input_text, expected=expected, output=output)
    response = client.messages.create(
        model=MODEL,
        max_tokens=200,
        messages=[{"role": "user", "content": prompt}],
    )
    text = response.content[0].text.strip().lower()
    last_line = text.splitlines()[-1].strip()
    return "correct" in last_line and "incorrect" not in last_line


# ---------------------------------------------------------------------------
# 3c. LLM-judge со шкалой 0-5 (ordinal scale) вместо бинарной оценки
# Используйте, когда "правильно/неправильно" слишком грубо —
# например, для оценки качества, полноты, тона, полезности ответа.
# ---------------------------------------------------------------------------

SCALE_RUBRIC = """You are grading the quality of a model's response on a 0-5 scale.

Task the model was given: {input}
Model's response: {output}

Grading scale (use ONLY these definitions, do not invent your own criteria):
0 = Completely wrong, irrelevant, or empty response
1 = Attempts the task but fails on nearly every requirement
2 = Partially correct; misses major requirements or has significant errors
3 = Mostly correct; minor errors or missing a secondary requirement
4 = Correct and complete; meets all stated requirements
5 = Correct, complete, and exceptionally clear/well-formatted

Think briefly through the response against the scale above.
Then respond with ONLY the final integer (0-5) on the last line, nothing else."""


def grade_scale_0_to_5(input_text: str, output: str) -> int:
    prompt = SCALE_RUBRIC.format(input=input_text, output=output)
    response = client.messages.create(
        model=MODEL,
        max_tokens=300,
        messages=[{"role": "user", "content": prompt}],
    )
    text = response.content[0].text.strip()
    last_line = text.splitlines()[-1].strip()
    # достаём первую цифру 0-5 из последней строки
    for char in last_line:
        if char in "012345":
            return int(char)
    return 0  # fallback, если модель не выдала чёткий балл


# ---------------------------------------------------------------------------
# 4. Прогон промпта на всех тест-кейсах
# ---------------------------------------------------------------------------

def run_prompt(input_text: str) -> str:
    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=20,
        messages=[{"role": "user", "content": build_prompt(input_text)}],
    )
    return response.content[0].text


def evaluate(test_cases, mode="exact_match"):
    """mode: 'exact_match' | 'llm_judge' | 'scale_0_5'"""
    results = []
    for case in test_cases:
        output = run_prompt(case.input)

        entry = {
            "input": case.input,
            "expected": case.expected,
            "output": output.strip(),
            "tags": case.tags,
        }

        if mode == "scale_0_5":
            entry["score"] = grade_scale_0_to_5(case.input, output)
        elif mode == "llm_judge":
            entry["passed"] = grade_with_llm_judge(case.input, case.expected, output)
        else:
            entry["passed"] = grade_exact_match(output, case.expected)

        results.append(entry)
    return results


def print_scale_report(results):
    total = len(results)
    avg_score = sum(r["score"] for r in results) / total if total else 0

    print(f"\n=== Средний балл: {avg_score:.2f} / 5 ===\n")

    for r in results:
        stars = "★" * r["score"] + "☆" * (5 - r["score"])
        tag_str = f" [{', '.join(r['tags'])}]" if r["tags"] else ""
        print(f"{stars} ({r['score']}/5) input: {r['input'][:50]!r}{tag_str}")
        print(f"   output: {r['output'][:80]!r}")


# ---------------------------------------------------------------------------
# 5. Отчёт
# ---------------------------------------------------------------------------

def print_report(results):
    total = len(results)
    passed = sum(r["passed"] for r in results)
    accuracy = passed / total if total else 0

    print(f"\n=== Результат: {passed}/{total} ({accuracy:.1%}) ===\n")

    for r in results:
        status = "✅" if r["passed"] else "❌"
        tag_str = f" [{', '.join(r['tags'])}]" if r["tags"] else ""
        print(f"{status} input: {r['input'][:50]!r}{tag_str}")
        print(f"   expected={r['expected']!r}  got={r['output']!r}")

    # отдельно — статистика по edge cases
    edge_cases = [r for r in results if "edge_case" in r["tags"]]
    if edge_cases:
        edge_passed = sum(r["passed"] for r in edge_cases)
        print(f"\nEdge cases: {edge_passed}/{len(edge_cases)} passed")


if __name__ == "__main__":
    print("Прогон с оценкой кодом (exact match)...")
    #results = evaluate(TEST_CASES, mode="exact_match")
    #print_report(results)

    # Раскомментируйте, чтобы оценить через LLM-judge как correct/incorrect
    # print("\nПрогон с оценкой через LLM-judge (correct/incorrect)...")
    # results_llm = evaluate(TEST_CASES, mode="llm_judge")
    # print_report(results_llm)

    # Раскомментируйте для оценки по шкале 0-5 (качество, полнота, тон и т.п.)
    print("\nПрогон с оценкой по шкале 0-5...")
    results_scale = evaluate(TEST_CASES, mode="scale_0_5")
    print_scale_report(results_scale)