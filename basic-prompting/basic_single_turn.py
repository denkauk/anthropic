import os

from dotenv import load_dotenv

import anthropic

load_dotenv()


def main():
    """Basic single-turn conversation demonstrating fundamental Claude usage."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    prompt = "Explain what a Large Language Model is in 3 sentences."

    print("=" * 80)

    print("BASIC SINGLE-TURN PROMPTING")

    print("=" * 80)

    print(f"\nPrompt: {prompt}\n")

    try:

        response = client.messages.create(

            model="claude-haiku-4-5",

            max_tokens=1024,

            messages=[

                {"role": "user", "content": prompt}

            ]

        )

        print(f"Response:\n{response.content[0].text}\n")

        # Anthropic-specific tracking

        print("-" * 80)

        print("RESPONSE METADATA:")

        print(f"  Model: {response.model}")

        print(f"  Stop Reason: {response.stop_reason}")

        print(f"  Input Tokens: {response.usage.input_tokens}")

        print(f"  Output Tokens: {response.usage.output_tokens}")

        print(f"  Total Tokens: {response.usage.input_tokens + response.usage.output_tokens}")

        print("=" * 80)



    except anthropic.APIError as e:

        print(f"API Error: {e}")

        raise


if __name__ == "__main__":
    main()