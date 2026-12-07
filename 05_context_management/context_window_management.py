import os
from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """Context window management and optimization strategies."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("CONTEXT WINDOW MANAGEMENT")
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

    # Strategy 1: Summarization for context compression
    print("STRATEGY 1: SUMMARIZATION FOR CONTEXT COMPRESSION")
    print("-" * 80)

    summarization_prompt = f"""
<document>
{long_document[:5000]}... [truncated for example]
</document>

Create a concise summary that captures the key information while reducing token count by at least 70%.
Focus on main topics, key features, and critical details.
"""

    summary_response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=2048,
        messages=[
            {
                "role": "user",
                # Перетворюємо контент на список словників
                "content": [
                    {
                        "type": "text",
                        "text": summarization_prompt,
                        # Директива кешування вбудовується сюди
                        "cache_control": {"type": "ephemeral"}
                    }
                ]
            }
        ]
    )

    summary = summary_response.content[0].text

    print(f"Summary:\n{summary[:500]}...\n")
    print(f"Original tokens (input): {summary_response.usage.input_tokens}")
    print(f"Summary tokens (output): {summary_response.usage.output_tokens}")
    print(
        f"Compression ratio: {(summary_response.usage.output_tokens / summary_response.usage.input_tokens) * 100:.1f}%")

    # Strategy 2: Targeted extraction
    print("\n" + "=" * 80)
    print("STRATEGY 2: TARGETED INFORMATION EXTRACTION")
    print("-" * 80)

    extraction_prompt = f"""
From this long document, extract ONLY information related to:
1. Security features
2. Performance specifications
3. API endpoints

<document>
{long_document}

Section 15: Our security model implements end-to-end encryption using AES-256...
Section 23: Performance benchmarks show 99.9% uptime with <100ms latency...
Section 34: API endpoints include /api/v1/users, /api/v1/products, /api/v1/orders...
</document>

Return only the relevant extracted information, organized by category.
"""

    extraction_response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        messages=[{"role": "user", "content": extraction_prompt}]
    )

    print(f"Extracted Information:\n{extraction_response.content[0].text}\n")
    print(f"Tokens used: {extraction_response.usage.input_tokens + extraction_response.usage.output_tokens}")

    # Strategy 3: Chunking for long conversations
    print("\n" + "=" * 80)
    print("STRATEGY 3: CONVERSATION SUMMARIZATION FOR LONG CHATS")
    print("-" * 80)

    # Simulate long conversation
    conversation_history = [
        {"role": "user", "content": "What are your security features?"},
        {"role": "assistant",
         "content": "We offer enterprise-grade security including end-to-end encryption, SOC 2 compliance, SSO integration, and role-based access control..."},
        {"role": "user", "content": "Tell me about performance."},
        {"role": "assistant",
         "content": "Our platform achieves 99.9% uptime with average response times under 100ms. We can handle 10,000 requests per second..."},
        {"role": "user", "content": "What about pricing?"},
        {"role": "assistant",
         "content": "We offer tiered pricing: Starter ($99/mo), Professional ($299/mo), and Enterprise (custom pricing)..."},
    ]

    # Summarize conversation to reduce context
    conv_text = "\n".join([f"{msg['role']}: {msg['content']}" for msg in conversation_history])

    summarize_conv_prompt = f"""
Summarize this conversation history, preserving key facts and context:

{conv_text}

Provide a concise summary that captures the essential information discussed.
"""

    conv_summary_response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=512,
        messages=[{"role": "user", "content": summarize_conv_prompt}]
    )

    print(f"Conversation Summary:\n{conv_summary_response.content[0].text}\n")

    print(f"Original conversation tokens: ~{conv_summary_response.usage.input_tokens}")
    print(f"Summary tokens: {conv_summary_response.usage.output_tokens}")

    # Now use summary for next turn
    new_question = "Based on what we discussed, which plan would you recommend for a team of 50?"

    optimized_messages = [
        {"role": "user", "content": f"Previous conversation summary: {conv_summary_response.content[0].text}"},
        {"role": "user", "content": new_question}
    ]

    final_response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        messages=optimized_messages
    )

    print(f"\nNew question: {new_question}")
    print(f"Answer: {final_response.content[0].text}\n")

    print("-" * 80)
    print("CONTEXT OPTIMIZATION SUMMARY:")
    print(
        f"  Tokens saved by summarization: {conv_summary_response.usage.input_tokens - conv_summary_response.usage.output_tokens}")
    print(f"  Final query tokens: {final_response.usage.input_tokens}")
    print("=" * 80)


if __name__ == "__main__":
    main()