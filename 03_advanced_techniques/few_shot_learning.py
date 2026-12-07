import os
from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """Few-shot learning with examples to guide Claude's output format."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("FEW-SHOT LEARNING")
    print("=" * 80)

    # Task: Extract structured data from unstructured text
    examples = """
Example 1:
Input: "John Smith called about the server being down. Priority: High. Ticket #1234"
Output: {"name": "John Smith", "issue": "server down", "priority": "high", "ticket": "1234"}

Example 2:
Input: "Sarah Johnson reported slow website performance this morning. Ticket #5678. Medium priority."
Output: {"name": "Sarah Johnson", "issue": "slow website", "priority": "medium", "ticket": "5678"}

Example 3:
Input: "Low priority request from Mike Davis - needs password reset - ticket 9012"
Output: {"name": "Mike Davis", "issue": "password reset", "priority": "low", "ticket": "9012"}
"""

    new_input = "Emergency! Lisa Chen says the database crashed. This is critical. Ref: TKT-4567"

    prompt = f"""
<examples>
{examples}
</examples>

<task>
Extract the same structured information from this new input:
{new_input}
</task>

Provide only the JSON output, following the same format as the examples.
"""

    print(f"Few-shot examples provided: 3")
    print(f"New input: {new_input}\n")

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}]
    )

    print(f"Extracted Output:\n{response.content[0].text}\n")

    print("-" * 80)
    print("RESPONSE METADATA:")
    print(f"  Stop Reason: {response.stop_reason}")
    print(f"  Input Tokens: {response.usage.input_tokens}")
    print(f"  Output Tokens: {response.usage.output_tokens}")
    print("=" * 80)


if __name__ == "__main__":
    main()