import os
from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """Context window management with caching - document in user message."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("CONTEXT WINDOW MANAGEMENT WITH CACHING (Document in Prompt)")
    print("=" * 80)

    # Simulate a very long document
    long_document = """
    COMPREHENSIVE PRODUCT DOCUMENTATION - VERSION 5.2

    """ + "\n\n".join([
        f"Section {i}: " + " ".join(
            [f"Content paragraph {j} with detailed information about feature {i}-{j}." for j in range(1, 21)])
        for i in range(1, 51)
    ])

    print(f"Original Document Length: {len(long_document)} characters")
    print(f"Approximate tokens: ~{len(long_document.split())}\n")

    # Strategy 2: Targeted extraction WITH CACHING (Document in User Message)
    print("STRATEGY 2: TARGETED EXTRACTION WITH DOCUMENT IN USER MESSAGE")
    print("-" * 80)

    # Request 1: Create cache with document in user message
    print("\nRequest 1: Creating cache (document in user message)...")

    extraction_response_1 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": f"<document>\n{long_document}\n</document>",
                        "cache_control": {"type": "ephemeral"}  # CACHE IN USER MESSAGE
                    },
                    {
                        "type": "text",
                        "text": """From this long document, extract ONLY information related to:
    1. Security features
    2. Performance specifications
    3. API endpoints

    Return only the relevant extracted information, organized by category."""
                    }
                ]
            }
        ]
    )

    print(f"Extracted Information:\n{extraction_response_1.content[0].text}\n")
    print(f"Tokens - Input: {extraction_response_1.usage.input_tokens}")
    print(f"Cache Creation: {getattr(extraction_response_1.usage, 'cache_creation_input_tokens', 0)}")
    print(f"Cache Read: {getattr(extraction_response_1.usage, 'cache_read_input_tokens', 0)}")
    print(f"Output: {extraction_response_1.usage.output_tokens}")

    # Request 2: Continue conversation with cached document
    print("\n" + "-" * 80)
    print("Request 2: Multi-turn with cached document...")

    # Build conversation history
    conversation = [
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": f"<document>\n{long_document}\n</document>",
                    "cache_control": {"type": "ephemeral"}  # SAME CACHE
                },
                {
                    "type": "text",
                    "text": "Extract security features."
                }
            ]
        },
        {
            "role": "assistant",
            "content": extraction_response_1.content
        },
        {
            "role": "user",
            "content": "Now extract version information and section structure."
        }
    ]

    extraction_response_2 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        messages=conversation
    )

    print(f"Extracted Information:\n{extraction_response_2.content[0].text}\n")
    print(f"Tokens - Input: {extraction_response_2.usage.input_tokens}")
    print(f"Cache Creation: {getattr(extraction_response_2.usage, 'cache_creation_input_tokens', 0)}")
    print(f"Cache Read: {getattr(extraction_response_2.usage, 'cache_read_input_tokens', 0)}")
    print(f"Output: {extraction_response_2.usage.output_tokens}")

    # Request 3: Another query on same document
    print("\n" + "-" * 80)
    print("Request 3: Fresh request with cached document...")

    extraction_response_3 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": f"<document>\n{long_document}\n</document>",
                        "cache_control": {"type": "ephemeral"}  # SAME CACHE
                    },
                    {
                        "type": "text",
                        "text": "List all feature references with their section numbers."
                    }
                ]
            }
        ]
    )

    print(f"Features: {extraction_response_3.usage.output_tokens} output tokens")
    print(f"Cache Read: {getattr(extraction_response_3.usage, 'cache_read_input_tokens', 0)}")

    # Calculate total savings
    print("\n" + "=" * 80)
    print("CACHING EFFICIENCY SUMMARY:")
    print("-" * 80)

    total_cache_creation = getattr(extraction_response_1.usage, 'cache_creation_input_tokens', 0)
    total_cache_reads = (
            getattr(extraction_response_2.usage, 'cache_read_input_tokens', 0) +
            getattr(extraction_response_3.usage, 'cache_read_input_tokens', 0)
    )

    regular_cost_equivalent = total_cache_reads  # What it would cost without cache
    actual_cache_cost = total_cache_reads * 0.1  # 90% discount
    savings_tokens = total_cache_reads * 0.9

    print(f"Cache Creation (1st request): {total_cache_creation} tokens")
    print(f"Total Cache Reads (2nd-3rd): {total_cache_reads} tokens")
    print(f"\nWithout caching:")
    print(f"  Would cost: {total_cache_creation + regular_cost_equivalent} tokens")
    print(f"\nWith caching:")
    print(f"  Actual cost: {total_cache_creation + int(actual_cache_cost)} tokens")
    print(f"  Savings: ~{int(savings_tokens)} tokens")
    print(f"  Cost reduction: {(savings_tokens / (total_cache_creation + regular_cost_equivalent)) * 100:.1f}%")

    print("\n" + "=" * 80)


if __name__ == "__main__":
    main()