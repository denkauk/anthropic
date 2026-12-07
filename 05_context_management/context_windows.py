import os
from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """Context window management and optimization strategies with prompt caching."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("CONTEXT WINDOW MANAGEMENT WITH CACHING")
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
        messages=[{"role": "user", "content": summarization_prompt}]
    )

    summary = summary_response.content[0].text

    print(f"Summary:\n{summary[:500]}...\n")
    print(f"Original tokens (input): {summary_response.usage.input_tokens}")
    print(f"Summary tokens (output): {summary_response.usage.output_tokens}")
    print(
        f"Compression ratio: {(summary_response.usage.output_tokens / summary_response.usage.input_tokens) * 100:.1f}%")

    # Strategy 2: Targeted extraction WITH CACHING
    print("\n" + "=" * 80)
    print("STRATEGY 2: TARGETED INFORMATION EXTRACTION WITH CACHING")
    print("-" * 80)

    # First request - creates cache
    print("\nRequest 1: Creating cache for document...")

    extraction_prompt_1 = """
From this long document, extract ONLY information related to:
1. Security features
2. Performance specifications
3. API endpoints

Return only the relevant extracted information, organized by category.
"""

    extraction_response_1 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        system=[
            {
                "type": "text",
                "text": "You are a technical documentation analyst. Extract specific information as requested."
            },
            {
                "type": "text",
                "text": f"<document>\n{long_document}\n</document>",
                "cache_control": {"type": "ephemeral"}  # CACHE THE LARGE DOCUMENT
            }
        ],
        messages=[{"role": "user", "content": extraction_prompt_1}]
    )

    print(f"Extracted Information:\n{extraction_response_1.content[0].text}\n")
    print(f"Tokens - Input: {extraction_response_1.usage.input_tokens}")
    print(f"Cache Creation: {getattr(extraction_response_1.usage, 'cache_creation_input_tokens', 0)}")
    print(f"Cache Read: {getattr(extraction_response_1.usage, 'cache_read_input_tokens', 0)}")
    print(f"Output: {extraction_response_1.usage.output_tokens}")
    print(
        f"Total: {extraction_response_1.usage.input_tokens + getattr(extraction_response_1.usage, 'cache_creation_input_tokens', 0) + extraction_response_1.usage.output_tokens}")

    # Second request - uses cache
    print("\n" + "-" * 80)
    print("Request 2: Using cached document for different extraction...")

    extraction_prompt_2 = """
From this long document, extract:
1. Version information
2. Section structure (how many sections, what topics)
3. Any numerical data or statistics

Return organized results.
"""

    extraction_response_2 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        system=[
            {
                "type": "text",
                "text": "You are a technical documentation analyst. Extract specific information as requested."
            },
            {
                "type": "text",
                "text": f"<document>\n{long_document}\n</document>",
                "cache_control": {"type": "ephemeral"}  # SAME CACHED DOCUMENT
            }
        ],
        messages=[{"role": "user", "content": extraction_prompt_2}]
    )

    print(f"Extracted Information:\n{extraction_response_2.content[0].text}\n")
    print(f"Tokens - Input: {extraction_response_2.usage.input_tokens}")
    print(f"Cache Creation: {getattr(extraction_response_2.usage, 'cache_creation_input_tokens', 0)}")
    print(f"Cache Read: {getattr(extraction_response_2.usage, 'cache_read_input_tokens', 0)}")
    print(f"Output: {extraction_response_2.usage.output_tokens}")
    print(
        f"Total: {extraction_response_2.usage.input_tokens + getattr(extraction_response_2.usage, 'cache_read_input_tokens', 0) + extraction_response_2.usage.output_tokens}")

    # Calculate savings
    cache_read_tokens = getattr(extraction_response_2.usage, 'cache_read_input_tokens', 0)
    regular_tokens_saved = cache_read_tokens * 0.9  # 90% cost savings

    print("\n" + "-" * 80)
    print("CACHING EFFICIENCY:")
    print(
        f"  Without cache (Request 1): {extraction_response_1.usage.input_tokens + getattr(extraction_response_1.usage, 'cache_creation_input_tokens', 0)} tokens")
    print(f"  With cache (Request 2): {extraction_response_2.usage.input_tokens + cache_read_tokens} tokens")
    print(f"  Cache read tokens: {cache_read_tokens}")
    print(f"  Effective savings: ~{int(regular_tokens_saved)} tokens (90% discount on cached portion)")
    print(
        f"  Cost reduction: ~{(regular_tokens_saved / (extraction_response_1.usage.input_tokens + getattr(extraction_response_1.usage, 'cache_creation_input_tokens', 0))) * 100:.1f}%")

    # Third request - continued cache usage
    print("\n" + "-" * 80)
    print("Request 3: Another extraction using same cache...")

    extraction_prompt_3 = """
Extract all feature references from the document. 
List them in a structured format with section numbers.
"""

    extraction_response_3 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        system=[
            {
                "type": "text",
                "text": "You are a technical documentation analyst. Extract specific information as requested."
            },
            {
                "type": "text",
                "text": f"<document>\n{long_document}\n</document>",
                "cache_control": {"type": "ephemeral"}  # SAME CACHED DOCUMENT
            }
        ],
        messages=[{"role": "user", "content": extraction_prompt_3}]
    )

    print(f"Features extracted: {extraction_response_3.usage.output_tokens} output tokens")
    print(f"Cache read tokens: {getattr(extraction_response_3.usage, 'cache_read_input_tokens', 0)}")

    # Strategy 3: Conversation summarization (keeping existing code)
    print("\n\n" + "=" * 80)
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

    # Total caching summary
    print("\n" + "=" * 80)
    print("TOTAL CACHING SAVINGS ACROSS ALL STRATEGIES:")
    print("-" * 80)

    total_cache_reads = (getattr(extraction_response_2.usage, 'cache_read_input_tokens', 0) +
                         getattr(extraction_response_3.usage, 'cache_read_input_tokens', 0))
    total_savings = total_cache_reads * 0.9

    print(f"  Total cache read tokens: {total_cache_reads}")
    print(f"  Estimated token savings: ~{int(total_savings)} tokens")
    print(f"  Cost reduction: ~90% on cached content")
    print("=" * 80)


if __name__ == "__main__":
    main()