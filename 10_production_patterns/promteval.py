import os
import re
from anthropic import Anthropic
from dotenv import load_dotenv

# Ініціалізація клієнта (за замовчуванням бере ANTHROPIC_API_KEY з оточення)
load_dotenv()
client = Anthropic()


# 1. ТЕСТОВИЙ НАБІР ДАНИХ (Вхідний запит та очікувані факти)
dataset = [
    {
        "customer_query": "Я хочу скасувати підписку. Мій емейл test@test.com. Поверніть мені гроші за цей місяць!",
        "ground_truth_facts": "Користувач вимагає скасування підписки, рефанд (повернення грошей) та вказав свій емейл."
    },
    {
        "customer_query": "Чому додаток видає помилку з кодом 500 при натисканні на кнопку оплати?",
        "ground_truth_facts": "Користувач зіткнувся з технічною помилкою (код 500) на етапі оплати."
    }
]

# 2. ПРОМПТ, ЯКИЙ МИ ОЦІНЮЄМО (Кандидат для тестування)
CANDIDATE_SYSTEM_PROMPT = """
Ти — оператор підтримки. Твоє завдання — коротко резюмувати суть проблеми клієнта для технічного відділу.
"""

# 3. ПРОМПТ МОДЕЛІ-СУДДІ (За методологією Anthropic — використовує XML-теги та чітку метрику)
JUDGE_SYSTEM_PROMPT = """
Ти — незалежний аудитор якості роботи ШІ. Твоє завдання — оцінити якість резюме, яке зробила інша модель.
Тобі буде надано:
- Оригінальний запит клієнта
- Очікувані факти (Ground Truth)
- Відповідь моделі-кандидата

Оціни відповідь за метрикою "Точність фактів" від 1 до 5 балів:
5 - Всі ключові факти збережено, немає вигадок.
3 - Головну суть передано, але втрачено важливу деталь (наприклад, емейл чи код помилки).
1 - Текст повністю перекручує зміст або містить галюцинації.

Помісти свої роздуми всередину тегів <thinking>.
Оцінку (лише одну цифру від 1 до 5) виведи СУВОРО всередині тегів <score>.
"""


def evaluate_prompt():
    print("=== ЗАПУСК ANTHROPIC PROMPT EVALUATION (MODEL-AS-A-JUDGE) ===\n")

    total_score = 0

    for i, case in enumerate(dataset, 1):
        # Крок А: Генеруємо відповідь тестовим промптом за допомогою швидкої моделі Haiku
        candidate_response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=150,
            temperature=0.0,
            system=CANDIDATE_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": case["customer_query"]}]
        )
        ai_output = candidate_response.content[0].text

        # Крок Б: Формуємо контекст для Моделі-Судді (використовуємо Sonnet для аналізу)
        judge_input = f"""
        <input_query>{case['customer_query']}</input_query>
        <expected_facts>{case['ground_truth_facts']}</expected_facts>
        <candidate_output>{ai_output}</candidate_output>
        """

        judge_response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=500,
            temperature=0.0,
            system=JUDGE_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": judge_input}]
        )
        judge_output = judge_response.content[0].text

        # Крок В: Парсимо оцінку з XML-тегу <score>
        score_match = re.search(r"<score>(\d)</score>", judge_output)
        score = int(score_match.group(1)) if score_match else 1
        total_score += score

        print(f"--- Тест #{i} ---")
        print(f"Вихід ШІ: {ai_output.strip()}")
        print(f"Оцінка судді: {score}/5")

        # Виведемо аргументацію судді, якщо оцінка не ідеальна
        if score < 5:
            thinking_match = re.search(r"<thinking>(.*?)</thinking>", judge_output, re.DOTALL)
            if thinking_match:
                print(f"Причина зниження балу: {thinking_match.group(1).strip()}")
        print("\n" + "=" * 30)

    # Розрахунок середньої метрики промпту
    avg_score = total_score / len(dataset)
    print(f"\n[ФІНАЛЬНА МЕТРИКА] Середня точність промпту: {avg_score:.2f} / 5.00")


if __name__ == "__main__":
    evaluate_prompt()
