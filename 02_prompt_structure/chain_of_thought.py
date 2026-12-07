import os
from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """Chain of thought prompting for complex reasoning tasks."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("CHAIN OF THOUGHT PROMPTING")
    print("=" * 80)

    # Problem requiring multi-step reasoning
    problem = """
A company has 120 employees. 60% work in engineering, 25% in sales, and the rest in operations.
If the company plans to hire 30% more engineers and 20% more sales people, how many total 
employees will the company have after hiring?
"""

    # Chain of thought prompt
    prompt = f"""
<problem>
{problem}
</problem>

<instructions>
Solve this problem step by step. Show your reasoning for each step:
1. Calculate current employee distribution
2. Calculate new hires for each department
3. Sum up the total

Think through each step carefully and show your work.
</instructions>
"""

    print(f"Problem:\n{problem}\n")

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}]
    )

    print(f"Chain of Thought Response:\n{response.content[0].text}\n")

    print("-" * 80)
    print("RESPONSE METADATA:")
    print(f"  Stop Reason: {response.stop_reason}")
    print(f"  Input Tokens: {response.usage.input_tokens}")
    print(f"  Output Tokens: {response.usage.output_tokens}")
    print("=" * 80)

    # Compare with non-CoT approach
    print("\n" + "=" * 80)
    print("COMPARISON: WITHOUT CHAIN OF THOUGHT")
    print("=" * 80)

    simple_prompt = f"{problem}\n\nProvide the answer."

    response_simple = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=2048,
        messages=[{"role": "user", "content": simple_prompt}]
    )

    print(f"Simple Response:\n{response_simple.content[0].text}\n")

    print("-" * 80)
    print("TOKEN COMPARISON:")
    print(f"  Chain of Thought Tokens: {response.usage.output_tokens}")
    print(f"  Simple Answer Tokens: {response_simple.usage.output_tokens}")
    print(f"  Difference: {response.usage.output_tokens - response_simple.usage.output_tokens}")
    print("=" * 80)


if __name__ == "__main__":
    main()