import os
from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """Multi-turn conversation with prompt caching."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("MULTI-TURN CONVERSATION WITH PROMPT CACHING")
    print("=" * 80)

    # Large conversation context (e.g., meeting transcript)
    conversation_context = """
MEETING TRANSCRIPT - Q4 Planning Session
Date: November 15, 2024
Attendees: Sarah (CEO), Mike (CTO), Jennifer (VP Product), David (VP Sales)

Sarah: Let's discuss our Q4 priorities. Mike, start with engineering.

Mike: We have three main initiatives. First, the API v3 migration - we're 60% complete, 
should finish by end of November. Second, the new analytics dashboard is in beta testing 
with 50 customers. We're seeing good engagement, average session time is up 40%. Third, 
infrastructure scaling - we've reduced latency by 35% and can now handle 50K concurrent users.

Jennifer: On the product side, we're launching two major features. The collaborative editing 
feature tested really well - 85% of beta users said they'd use it daily. We're targeting 
December 1st launch. The mobile app redesign is tracking for December 15th. Early feedback 
shows 30% improvement in task completion time.

David: Sales pipeline is strong. We have $2.3M in qualified opportunities for Q4. Enterprise 
deals are taking longer - average 45 days vs 30 days last quarter. We've closed $850K so far 
this quarter. The new pricing model is performing well - average deal size up 25% to $45K.

Sarah: Great updates. Let's talk challenges. Mike?

Mike: Recruiting is our biggest challenge. We have 8 open engineering positions, only filled 
2 in the last month. Also seeing some technical debt issues in the legacy codebase that are 
slowing down the API migration.

Jennifer: We need more user research capacity. Current team can only handle 2 studies per 
month, but we need 4-5 to properly inform our roadmap. Also, the design system needs updating 
- it's becoming inconsistent across products.

David: Main challenge is competition. Two new entrants in our space, both well-funded. They're 
undercutting us on price. We need stronger differentiation messaging. Customer success team 
is also overloaded - each CSM managing 40 accounts vs recommended 25.

Sarah: For Q1 2025, our priorities are: 1) Complete API v3 migration, 2) Scale customer success 
team, 3) Accelerate hiring, 4) Develop competitive differentiation strategy. Budget allocated: 
$500K for hiring, $200K for competitive analysis and positioning, $150K for tooling and infrastructure.
"""

    print(f"Cached Context Size: {len(conversation_context)} characters\n")

    # Conversation history
    conversation_messages = []

    # Create system prompt with caching
    system_blocks = [
        {
            "type": "text",
            "text": "You are an executive assistant helping to analyze and extract insights from meeting transcripts."
        },
        {
            "type": "text",
            "text": conversation_context,
            "cache_control": {"type": "ephemeral"}  # Cache the large context
        }
    ]

    # Turn 1
    print("TURN 1")
    print("-" * 80)
    user_msg_1 = "What were the main challenges discussed in each department?"
    conversation_messages.append({"role": "user", "content": user_msg_1})

    print(f"User: {user_msg_1}\n")

    response_1 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        system=system_blocks,
        messages=conversation_messages
    )

    assistant_msg_1 = response_1.content[0].text
    conversation_messages.append({"role": "assistant", "content": assistant_msg_1})

    print(f"Assistant: {assistant_msg_1}\n")
    print(f"Tokens - Input: {response_1.usage.input_tokens}, " +
          f"Cache Creation: {getattr(response_1.usage, 'cache_creation_input_tokens', 0)}, " +
          f"Cache Read: {getattr(response_1.usage, 'cache_read_input_tokens', 0)}, " +
          f"Output: {response_1.usage.output_tokens}")

    # Turn 2
    print("\n" + "=" * 80)
    print("TURN 2")
    print("-" * 80)
    user_msg_2 = "What is the total Q4 budget allocated and how is it distributed?"
    conversation_messages.append({"role": "user", "content": user_msg_2})

    print(f"User: {user_msg_2}\n")

    response_2 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        system=system_blocks,  # Same cached context
        messages=conversation_messages
    )

    assistant_msg_2 = response_2.content[0].text
    conversation_messages.append({"role": "assistant", "content": assistant_msg_2})

    print(f"Assistant: {assistant_msg_2}\n")
    print(f"Tokens - Input: {response_2.usage.input_tokens}, " +
          f"Cache Creation: {getattr(response_2.usage, 'cache_creation_input_tokens', 0)}, " +
          f"Cache Read: {getattr(response_2.usage, 'cache_read_input_tokens', 0)}, " +
          f"Output: {response_2.usage.output_tokens}")

    # Turn 3
    print("\n" + "=" * 80)
    print("TURN 3")
    print("-" * 80)
    user_msg_3 = "Create a summary of the sales pipeline status with key metrics."
    conversation_messages.append({"role": "user", "content": user_msg_3})

    print(f"User: {user_msg_3}\n")

    response_3 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        system=system_blocks,  # Still using cached context
        messages=conversation_messages
    )

    assistant_msg_3 = response_3.content[0].text

    print(f"Assistant: {assistant_msg_3}\n")
    print(f"Tokens - Input: {response_3.usage.input_tokens}, " +
          f"Cache Creation: {getattr(response_3.usage, 'cache_creation_input_tokens', 0)}, " +
          f"Cache Read: {getattr(response_3.usage, 'cache_read_input_tokens', 0)}, " +
          f"Output: {response_3.usage.output_tokens}")

    # Summary
    print("\n" + "=" * 80)
    print("MULTI-TURN CACHING SUMMARY:")
    print("-" * 80)

    total_cache_creation = (getattr(response_1.usage, 'cache_creation_input_tokens', 0) +
                            getattr(response_2.usage, 'cache_creation_input_tokens', 0) +
                            getattr(response_3.usage, 'cache_creation_input_tokens', 0))

    total_cache_reads = (getattr(response_1.usage, 'cache_read_input_tokens', 0) +
                         getattr(response_2.usage, 'cache_read_input_tokens', 0) +
                         getattr(response_3.usage, 'cache_read_input_tokens', 0))

    total_input = (response_1.usage.input_tokens +
                   response_2.usage.input_tokens +
                   response_3.usage.input_tokens)

    total_output = (response_1.usage.output_tokens +
                    response_2.usage.output_tokens +
                    response_3.usage.output_tokens)

    print(f"  Conversation Turns: 3")
    print(f"  Total Input Tokens: {total_input}")
    print(f"  Total Cache Creation Tokens: {total_cache_creation}")
    print(f"  Total Cache Read Tokens: {total_cache_reads}")
    print(f"  Total Output Tokens: {total_output}")
    print(f"  Total Tokens: {total_input + total_cache_creation + total_cache_reads + total_output}")
    print(
        f"\n  Cache Hit Rate: {(total_cache_reads / (total_cache_reads + total_cache_creation) * 100) if (total_cache_reads + total_cache_creation) > 0 else 0:.1f}%")
    print(f"  Estimated Cost Savings: ~{int(total_cache_reads * 0.9)} tokens (90% discount on cached reads)")
    print("=" * 80)


if __name__ == "__main__":
    main()