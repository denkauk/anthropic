import os
from random import triangular

from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """Multi-turn conversation demonstrating conversation history management."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("MULTI-TURN CONVERSATION")
    print("=" * 80)

    # Conversation history
    conversation = []

    # Turn 1
    user_message_1 = "What are the three primary colors?"
    conversation.append({"role": "user", "content": user_message_1})

    print(f"\nUser: {user_message_1}")

    response_1 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        messages=conversation
    )

    assistant_message_1 = response_1.content[0].text
    conversation.append({"role": "assistant", "content": assistant_message_1})

    print(f"Assistant: {assistant_message_1}")
    print(f"[Stop Reason: {response_1.stop_reason}, Tokens: {response_1.usage.output_tokens}]")

    # Turn 2 - referencing previous context
    user_message_2 = "Can you mix them to create secondary colors? Give examples."
    conversation.append({"role": "user", "content": user_message_2})

    print(f"\nUser: {user_message_2}")

    response_2 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        messages=conversation
    )

    assistant_message_2 = response_2.content[0].text
    conversation.append({"role": "assistant", "content": assistant_message_2})

    print(f"Assistant: {assistant_message_2}")
    print(f"[Stop Reason: {response_2.stop_reason}, Tokens: {response_2.usage.output_tokens}]")

    # Turn 3 - deeper context reference
    user_message_3 = "What happens if I mix all three together?"
    conversation.append({"role": "user", "content": user_message_3})

    print(f"\nUser: {user_message_3}")

    response_3 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        messages=conversation
    )

    assistant_message_3 = response_3.content[0].text

    print(f"Assistant: {assistant_message_3}")
    print(f"[Stop Reason: {response_3.stop_reason}, Tokens: {response_3.usage.output_tokens}]")

    # Total cost tracking
    total_input_tokens = (response_1.usage.input_tokens +
                          response_2.usage.input_tokens +
                          response_3.usage.input_tokens)
    total_output_tokens = (response_1.usage.output_tokens +
                           response_2.usage.output_tokens +
                           response_3.usage.output_tokens)

    print("\n" + "=" * 80)
    print("CONVERSATION SUMMARY:")
    print(f"  Total Turns: 3")
    print(f"  Total Input Tokens: {total_input_tokens}")
    print(f"  Total Output Tokens: {total_output_tokens}")
    print(f"  Total Tokens: {total_input_tokens + total_output_tokens}")
    print("=" * 80)


if __name__ == "__main__":
    main()