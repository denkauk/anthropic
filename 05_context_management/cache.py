import os
import time
from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """Demonstration of when cache is READ vs CREATED."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("CACHE READ vs CACHE CREATION - TIMING DEMO")
    print("=" * 80)

    long_document = "Section content. " * 3000  # ~6000 tokens

    print(f"Document size: ~{len(long_document.split())} tokens\n")

    # =========================================================================
    # SCENARIO A: System-based caching
    # =========================================================================
    print("SCENARIO A: System-based Caching")
    print("-" * 80)

    # Request A1: Create cache
    print("\nA1. First request (creates cache):")
    response_a1 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=256,
        system=[
            {"type": "text", "text": "You are an analyst."},
            {"type": "text", "text": f"<doc>{long_document}</doc>",
             "cache_control": {"type": "ephemeral"}}
        ],
        messages=[{"role": "user", "content": "Summarize section 1"}]
    )

    print(f"  Input tokens: {response_a1.usage.input_tokens}")
    print(f"  Cache CREATION: {getattr(response_a1.usage, 'cache_creation_input_tokens', 0)} ← КЭШ СОЗДАН")
    print(f"  Cache READ: {getattr(response_a1.usage, 'cache_read_input_tokens', 0)}")

    time.sleep(1)  # Small delay

    # Request A2: Read cache (new independent request)
    print("\nA2. Second request with SAME system (reads cache):")
    response_a2 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=256,
        system=[
            {"type": "text", "text": "You are an analyst."},
            {"type": "text", "text": f"<doc>{long_document}</doc>",
             "cache_control": {"type": "ephemeral"}}  # SAME CONTENT
        ],
        messages=[{"role": "user", "content": "Summarize section 2"}]
    )

    print(f"  Input tokens: {response_a2.usage.input_tokens}")
    print(f"  Cache CREATION: {getattr(response_a2.usage, 'cache_creation_input_tokens', 0)}")
    print(f"  Cache READ: {getattr(response_a2.usage, 'cache_read_input_tokens', 0)} ← КЭШ ПРОЧИТАН ✅")

    # Request A3: Different system (creates NEW cache)
    print("\nA3. Third request with MODIFIED system (creates NEW cache):")
    response_a3 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=256,
        system=[
            {"type": "text", "text": "You are a SENIOR analyst."},  # CHANGED!
            {"type": "text", "text": f"<doc>{long_document}</doc>",
             "cache_control": {"type": "ephemeral"}}
        ],
        messages=[{"role": "user", "content": "Summarize section 3"}]
    )

    print(f"  Input tokens: {response_a3.usage.input_tokens}")
    print(
        f"  Cache CREATION: {getattr(response_a3.usage, 'cache_creation_input_tokens', 0)} ← НОВЫЙ КЭШ (system изменился)")
    print(f"  Cache READ: {getattr(response_a3.usage, 'cache_read_input_tokens', 0)}")

    # =========================================================================
    # SCENARIO B: User message caching
    # =========================================================================
    print("\n\n" + "=" * 80)
    print("SCENARIO B: User Message Caching")
    print("-" * 80)

    # Request B1: Create cache
    print("\nB1. First request (creates cache):")
    response_b1 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=256,
        messages=[{
            "role": "user",
            "content": [
                {"type": "text", "text": f"<doc>{long_document}</doc>",
                 "cache_control": {"type": "ephemeral"}},
                {"type": "text", "text": "Summarize section 1"}
            ]
        }]
    )

    print(f"  Cache CREATION: {getattr(response_b1.usage, 'cache_creation_input_tokens', 0)} ← КЭШ СОЗДАН")
    print(f"  Cache READ: {getattr(response_b1.usage, 'cache_read_input_tokens', 0)}")

    time.sleep(1)

    # Request B2: Multi-turn (reads cache)
    print("\nB2. Multi-turn continuation (reads cache):")
    response_b2 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=256,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": f"<doc>{long_document}</doc>",
                     "cache_control": {"type": "ephemeral"}},  # SAME
                    {"type": "text", "text": "Summarize section 1"}
                ]
            },
            {"role": "assistant", "content": response_b1.content},
            {"role": "user", "content": "Now section 2"}  # Continue conversation
        ]
    )

    print(f"  Cache CREATION: {getattr(response_b2.usage, 'cache_creation_input_tokens', 0)}")
    print(f"  Cache READ: {getattr(response_b2.usage, 'cache_read_input_tokens', 0)} ← КЭШ ПРОЧИТАН ✅")

    # Request B3: New independent request (reads cache)
    print("\nB3. New independent request (reads cache):")
    response_b3 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=256,
        messages=[{
            "role": "user",
            "content": [
                {"type": "text", "text": f"<doc>{long_document}</doc>",
                 "cache_control": {"type": "ephemeral"}},  # SAME
                {"type": "text", "text": "Summarize section 3"}
            ]
        }]
    )

    print(f"  Cache CREATION: {getattr(response_b3.usage, 'cache_creation_input_tokens', 0)}")
    print(f"  Cache READ: {getattr(response_b3.usage, 'cache_read_input_tokens', 0)} ← КЭШ ПРОЧИТАН ✅")

    # =========================================================================
    # SCENARIO C: Cache expiration
    # =========================================================================
    print("\n\n" + "=" * 80)
    print("SCENARIO C: Cache Expiration (5 minute TTL)")
    print("-" * 80)

    print("\nNote: Cache expires after 5 minutes of non-use")
    print("If you wait >5 minutes between requests, cache_creation will trigger again")
    print("Each cache read EXTENDS the TTL by another 5 minutes from that point")

    # Summary
    print("\n\n" + "=" * 80)
    print("SUMMARY: When Cache is READ")
    print("=" * 80)

    print("""
✅ Cache READ occurs when:
   1. Exact same cached content (byte-for-byte)
   2. Within 5-minute TTL window
   3. Same cache_control location
   4. Either:
      - Same system parameter (Approach 1)
      - Same user message prefix (Approach 2)
      - Multi-turn with cached history

❌ Cache CREATION occurs when:
   1. First time seeing this content
   2. Cache expired (>5 minutes since last use)
   3. Any change to cached content
   4. Different cache_control position

💡 Key Insight:
   - System caching: Best for INDEPENDENT requests
   - User caching: Works for BOTH multi-turn AND independent
   - Both approaches read cache equally well
   - TTL refreshes on each cache read
""")

    print("=" * 80)


if __name__ == "__main__":
    main()