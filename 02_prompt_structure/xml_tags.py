import os
from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """XML tags for structured prompt organization - Anthropic best practice."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)

    print("XML TAGS FOR PROMPT STRUCTURE")

    print("=" * 80)

    # Example: Document analysis with clear separation

    document = """

    Q3 Financial Results:

    - Revenue: $50M (up 25% YoY)

    - Expenses: $35M (up 15% YoY)

    - Net Income
    : $15M
    - Customer Growth: 10,000 new customers
    - Churn Rate: 3.5%
    """
    question = "What are the key profitability metrics?"

    prompt = f"""
    <document>
    {document}
    </document>
    <question>
    {question}
    </question>
    <instructions>
    Analyze the document and answer the question. Structure your response with:
    1. Direct answer to the question
    2. Supporting data from the document
    3. Key insights or concerns
    </instructions>
    """
    print(f"Prompt with XML tags:\n{prompt}\n")

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}]
    )

    print(f"Response:\n{response.content[0].text}\n")

    # Track metrics
    print("-" * 80)
    print("RESPONSE METADATA:")
    print(f"  Model: {response.model}")
    print(f"  Stop Reason: {response.stop_reason}")
    print(f"  Input Tokens: {response.usage.input_tokens}")
    print(f"  Output Tokens: {response.usage.output_tokens}")
    print("=" * 80)
if __name__ == "__main__":
    main()