import os
from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """Response prefilling to control output format and structure."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("RESPONSE PREFILLING")
    print("=" * 80)

    user_query = "Analyze the pros and cons of microservices architecture."

    # Prefill to ensure JSON format
    prefill_text = '{"analysis": "'

    print(f"User Query: {user_query}")
    print(f"Prefill: {prefill_text}\n")

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=2048,
        messages=[
            {"role": "user", "content": user_query},
            {"role": "assistant", "content": prefill_text}  # Prefill assistant response
        ]
    )

    # Combine prefill with response
    full_response = prefill_text + response.content[0].text

    print(f"Complete Response:\n{full_response}\n")

    print("-" * 80)
    print("RESPONSE METADATA:")
    print(f"  Stop Reason: {response.stop_reason}")
    print(f"  Input Tokens: {response.usage.input_tokens}")
    print(f"  Output Tokens: {response.usage.output_tokens}")
    print("=" * 80)

    # Example 2: Prefill for specific formatting
    print("\n" + "=" * 80)
    print("PREFILL EXAMPLE 2: SPECIFIC FORMAT CONTROL")
    print("=" * 80)

    question = "What are the main features of Python?"
    prefill_list = "Here are the main features of Python:\n1."

    print(f"Question: {question}")
    print(f"Prefill: {prefill_list}\n")

    response_2 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        messages=[
            {"role": "user", "content": question},
            {"role": "assistant", "content": prefill_list}
        ]
    )

    full_response_2 = prefill_list + response_2.content[0].text

    print(f"Complete Response:\n{full_response_2}\n")

    print("-" * 80)
    print("METADATA:")
    print(f"  Stop Reason: {response_2.stop_reason}")
    print(f"  Output Tokens: {response_2.usage.output_tokens}")
    print("=" * 80)


if __name__ == "__main__":
    main()