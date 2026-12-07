import os
from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """Basic streaming for real-time response generation."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("BASIC STREAMING")
    print("=" * 80)

    prompt = "Write a detailed explanation of how neural networks learn, including the concepts of forward propagation, backpropagation, and gradient descent."

    print(f"Prompt: {prompt}\n")
    print("Streaming response:\n")
    print("-" * 80)

    full_response = ""
    input_tokens = 0
    output_tokens = 0

    with client.messages.stream(
            model="claude-haiku-4-5",
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}]
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
            full_response += text

        # Get final message metadata
        final_message = stream.get_final_message()
        input_tokens = final_message.usage.input_tokens
        output_tokens = final_message.usage.output_tokens
        stop_reason = final_message.stop_reason

    print("\n" + "-" * 80)
    print("\nSTREAMING COMPLETE")
    print(f"  Stop Reason: {stop_reason}")
    print(f"  Input Tokens: {input_tokens}")
    print(f"  Output Tokens: {output_tokens}")
    print(f"  Total Characters Streamed: {len(full_response)}")
    print("=" * 80)

    # Example 2: Streaming with event handling
    print("\n" + "=" * 80)
    print("STREAMING WITH EVENT HANDLING")
    print("=" * 80)

    prompt2 = "List the top 10 programming languages in 2024 with brief descriptions."

    print(f"Prompt: {prompt2}\n")
    print("Streaming with event details:\n")

    event_count = 0
    content_blocks = []

    with client.messages.stream(
            model="claude-haiku-4-5",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt2}]
    ) as stream:
        for event in stream:
            event_count += 1

            if event.type == "message_start":
                print(f"[Event {event_count}] Message started")
                print(f"  Model: {event.message.model}")
                print(f"  Role: {event.message.role}")

            elif event.type == "content_block_start":
                print(f"[Event {event_count}] Content block {event.index} started (type: {event.content_block.type})")

            elif event.type == "content_block_delta":
                if hasattr(event.delta, 'text'):
                    print(event.delta.text, end="", flush=True)

            elif event.type == "content_block_stop":
                print(f"\n[Event {event_count}] Content block {event.index} stopped")

            elif event.type == "message_delta":
                print(f"\n[Event {event_count}] Message delta - Stop reason: {event.delta.stop_reason}")

            elif event.type == "message_stop":
                print(f"[Event {event_count}] Message stopped")

        final_msg = stream.get_final_message()

    print("\n" + "-" * 80)
    print(f"Total Events: {event_count}")
    print(f"Input Tokens: {final_msg.usage.input_tokens}")
    print(f"Output Tokens: {final_msg.usage.output_tokens}")
    print("=" * 80)


if __name__ == "__main__":
    main()