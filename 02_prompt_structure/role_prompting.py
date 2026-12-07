import os
from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """Role prompting to guide Claude's behavior and expertise."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("ROLE PROMPTING")
    print("=" * 80)

    # Example: Technical expert role
    role_prompt = """You are a senior DevOps engineer with 10 years of experience in Kubernetes and cloud infrastructure. You provide practical, production-ready advice with attention to security and scalability."""

    user_question = "How should I handle secrets management in a Kubernetes cluster?"

    print(f"Role: {role_prompt}\n")
    print(f"Question: {user_question}\n")

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=2048,
        system=role_prompt,  # System parameter for role definition
        messages=[
            {"role": "user", "content": user_question}
        ]
    )

    print(f"Response:\n{response.content[0].text}\n")

    print("-" * 80)
    print("RESPONSE METADATA:")
    print(f"  Stop Reason: {response.stop_reason}")
    print(f"  Input Tokens: {response.usage.input_tokens}")
    print(f"  Output Tokens: {response.usage.output_tokens}")
    print("=" * 80)

    # Example 2: Different role for comparison
    print("\n" + "=" * 80)
    print("ROLE CHANGE: BEGINNER-FRIENDLY EDUCATOR")
    print("=" * 80)

    educator_role = """You are a patient teacher explaining technology concepts to beginners. Use simple language, analogies, and break down complex topics into easy-to-understand steps."""

    response_2 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=2048,
        system=educator_role,
        messages=[
            {"role": "user", "content": user_question}
        ]
    )

    print(f"\nResponse with different role:\n{response_2.content[0].text}\n")

    print("-" * 80)
    print("COMPARISON:")
    print(f"  Expert Role Output Tokens: {response.usage.output_tokens}")
    print(f"  Educator Role Output Tokens: {response_2.usage.output_tokens}")
    print("=" * 80)


if __name__ == "__main__":
    main()