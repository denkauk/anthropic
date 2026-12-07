import os
from dotenv import load_dotenv
import anthropic
from anthropic import APIError

load_dotenv()


def main():
    """Token limit handling and context management."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("TOKEN LIMIT HANDLING")
    print("=" * 80)

    def estimate_tokens(text):
        """Rough token estimation (actual tokenization may vary)."""
        # Approximate: 1 token ≈ 4 characters for English text
        return len(text) // 4

    def truncate_to_token_limit(text, max_tokens, preserve_end=False):
        """Truncate text to approximate token limit."""
        estimated_chars = max_tokens * 4
        if len(text) <= estimated_chars:
            return text

        if preserve_end:
            # Keep the end of the text (useful for maintaining context)
            return "...[truncated]..." + text[-estimated_chars:]
        else:
            # Keep the beginning
            return text[:estimated_chars] + "...[truncated]"

    # Test 1: Handling large input
    print("\nTEST 1: Large Input Handling")
    print("-" * 80)

    large_text = " ".join([f"Paragraph {i}: " + " ".join(["Sample content text."] * 20) for i in range(1, 200)])

    estimated_tokens = estimate_tokens(large_text)
    print(f"Original text tokens (estimated): {estimated_tokens}")
    print(f"Original text length: {len(large_text)} characters")

    # Set max input tokens (leaving room for system prompt and response)
    max_input_tokens = 4000
    truncated_text = truncate_to_token_limit(large_text, max_input_tokens)

    print(f"Truncated to: ~{estimate_tokens(truncated_text)} tokens")
    print(f"Truncated length: {len(truncated_text)} characters")

    try:
        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=1024,
            messages=[{
                "role": "user",
                "content": f"Summarize this text:\n\n{truncated_text}"
            }]
        )

        print(f"\n✓ Request successful")
        print(f"  Actual input tokens: {response.usage.input_tokens}")
        print(f"  Output tokens: {response.usage.output_tokens}")
        print(f"  Summary: {response.content[0].text[:200]}...")

    except APIError as e:
        print(f"✗ Error: {e}")

    # Test 2: Chunking strategy
    print("\n\n" + "=" * 80)
    print("TEST 2: Chunking Strategy for Very Large Documents")
    print("-" * 80)

    def chunk_text(text, chunk_size_tokens=2000, overlap_tokens=200):
        """Split text into overlapping chunks."""
        chunk_size_chars = chunk_size_tokens * 4
        overlap_chars = overlap_tokens * 4

        chunks = []
        start = 0

        while start < len(text):
            end = start + chunk_size_chars
            chunk = text[start:end]
            chunks.append(chunk)
            start = end - overlap_chars if end < len(text) else end

        return chunks

    very_large_text = " ".join(
        [f"Section {i}: " + " ".join(["Detailed information content."] * 30) for i in range(1, 100)])

    chunks = chunk_text(very_large_text, chunk_size_tokens=2000, overlap_tokens=200)

    print(f"Original text tokens (estimated): {estimate_tokens(very_large_text)}")
    print(f"Number of chunks: {len(chunks)}")
    print(f"Average chunk size: {sum(estimate_tokens(c) for c in chunks) // len(chunks)} tokens")

    # Process first chunk as example
    print(f"\nProcessing first chunk...")

    try:
        chunk_response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=512,
            messages=[{
                "role": "user",
                "content": f"Summarize this section (part 1 of {len(chunks)}):\n\n{chunks[0]}"
            }]
        )

        print(f"✓ Chunk processed successfully")
        print(f"  Input tokens: {chunk_response.usage.input_tokens}")
        print(f"  Output tokens: {chunk_response.usage.output_tokens}")
        print(f"  Summary: {chunk_response.content[0].text[:150]}...")

    except APIError as e:
        print(f"✗ Error processing chunk: {e}")

    # Test 3: Dynamic max_tokens adjustment
    print("\n\n" + "=" * 80)
    print("TEST 3: Dynamic max_tokens Adjustment")
    print("-" * 80)

    def get_safe_max_tokens(input_text, model_limit=200000, safety_margin=1000):
        """Calculate safe max_tokens based on input size."""
        input_tokens = estimate_tokens(input_text)
        available_tokens = model_limit - input_tokens - safety_margin

        # Cap at reasonable maximum for output
        max_output = min(available_tokens, 4096)

        return max(max_output, 256)  # Ensure minimum of 256 tokens

    test_inputs = [
        ("Short query", "What is Python?"),
        ("Medium query", "Explain object-oriented programming concepts. " * 50),
        ("Large query", "Describe software architecture patterns. " * 500)
    ]

    for name, text in test_inputs:
        safe_max = get_safe_max_tokens(text)
        print(f"\n{name}:")
        print(f"  Input tokens (estimated): {estimate_tokens(text)}")
        print(f"  Safe max_tokens: {safe_max}")

        try:
            response = client.messages.create(
                model="claude-haiku-4-5",
                max_tokens=safe_max,
                messages=[{"role": "user", "content": text}]
            )

            print(f"  ✓ Success - actual input: {response.usage.input_tokens}, output: {response.usage.output_tokens}")

        except APIError as e:
            print(f"  ✗ Error: {e}")

    # Test 4: Conversation history management
    print("\n\n" + "=" * 80)
    print("TEST 4: Conversation History Management")
    print("-" * 80)

    def manage_conversation_history(messages, max_history_tokens=10000):
        """Trim conversation history to fit within token limit."""

        total_tokens = sum(estimate_tokens(str(msg.get('content', ''))) for msg in messages)

        print(f"Current conversation tokens (estimated): {total_tokens}")

        if total_tokens <= max_history_tokens:
            print("✓ Conversation within limits")
            return messages

        print(f"⚠ Conversation exceeds limit, trimming...")

        # Strategy: Keep system message, recent messages, summarize old ones
        # Keep last N messages that fit
        trimmed = []
        current_tokens = 0

        for msg in reversed(messages):
            msg_tokens = estimate_tokens(str(msg.get('content', '')))
            if current_tokens + msg_tokens <= max_history_tokens:
                trimmed.insert(0, msg)
                current_tokens += msg_tokens
            else:
                break

        print(f"✓ Trimmed to {len(trimmed)} messages (~{current_tokens} tokens)")
        return trimmed

    # Simulate long conversation
    long_conversation = [
        {"role": "user", "content": "What is machine learning?"},
        {"role": "assistant", "content": "Machine learning is... " + "explanation " * 100},
        {"role": "user", "content": "Tell me about neural networks."},
        {"role": "assistant", "content": "Neural networks are... " + "description " * 100},
        {"role": "user", "content": "Explain deep learning."},
        {"role": "assistant", "content": "Deep learning is... " + "details " * 100},
        {"role": "user", "content": "What about reinforcement learning?"},
    ]

    managed_conversation = manage_conversation_history(long_conversation, max_history_tokens=1000)

    print(f"\nOriginal messages: {len(long_conversation)}")
    print(f"Managed messages: {len(managed_conversation)}")

    print("\n" + "=" * 80)
    print("TOKEN LIMIT HANDLING STRATEGIES DEMONSTRATED")
    print("=" * 80)


if __name__ == "__main__":
    main()