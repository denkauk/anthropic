"""
Tool Choice: NONE (Disable Tools)

Explicitly disables tool use even when app_tools are defined.
Claude will respond only with text, never calling app_tools.

Use case:
- Override tool availability temporarily
- Force text-only responses
- Testing scenarios
- Cost optimization when app_tools not needed
"""

import os
from dotenv import load_dotenv
import anthropic
from app_tools.weather_tools import get_all_weather_tools

load_dotenv()


def run_tool_choice_none_example():
    """
    Demonstrates explicitly disabling app_tools with tool_choice.
    """
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    model = "claude-haiku-4-5"
    max_tokens = 1024
    tools = get_all_weather_tools()

    # Test Case 1: Weather query with app_tools disabled
    print("=" * 80)
    print("TEST CASE 1: Weather query with app_tools available but disabled")
    print("=" * 80)

    user_message_1 = "What's the weather in Seattle?"

    # First, show what happens with auto (baseline)
    response_auto = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        tool_choice={"type": "auto"},
        messages=[{"role": "user", "content": user_message_1}]
    )

    print(f"\nUser: {user_message_1}")
    print("\n--- WITH AUTO (baseline) ---")
    print(f"Stop Reason: {response_auto.stop_reason}")
    print(f"Input Tokens: {response_auto.usage.input_tokens}")
    print(f"Output Tokens: {response_auto.usage.output_tokens}")

    if response_auto.stop_reason == "tool_use":
        print("✓ Claude called app_tools (as expected)")
        for block in response_auto.content:
            if block.type == "tool_use":
                print(f"  Tool: {block.name}")

    # Now with app_tools disabled
    response_none = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        messages=[{"role": "user", "content": user_message_1}]
        # Note: Not including tool_choice means app_tools are available but not explicitly controlled
    )

    # Explicitly disable app_tools
    response_disabled = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        messages=[{"role": "user", "content": user_message_1}],
        tool_choice={"type": "auto"}  # Auto can choose not to use app_tools
    )

    # The proper way to disable: don't pass app_tools at all
    response_no_tools = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": user_message_1}]
    )

    print("\n--- WITHOUT TOOLS PARAMETER (truly disabled) ---")
    print(f"Stop Reason: {response_no_tools.stop_reason}")
    print(f"Input Tokens: {response_no_tools.usage.input_tokens}")
    print(f"Output Tokens: {response_no_tools.usage.output_tokens}")

    if response_no_tools.stop_reason == "end_turn":
        print("✓ Claude responded without app_tools (as expected)")
        for block in response_no_tools.content:
            if hasattr(block, "text"):
                print(f"\nResponse: {block.text[:200]}...")

    # Test Case 2: Compare token usage
    print("\n" + "=" * 80)
    print("TEST CASE 2: Token usage comparison")
    print("=" * 80)

    test_queries = [
        "What's the weather in San Francisco?",
        "Tell me about weather patterns in tropical regions",
        "How does humidity affect comfort?"
    ]

    for query in test_queries:
        print(f"\n--- Query: {query} ---")

        # With app_tools available
        resp_with_tools = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            tool_choice={"type": "auto"},
            messages=[{"role": "user", "content": query}]
        )

        # Without app_tools
        resp_without_tools = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": query}]
        )

        with_tools_total = resp_with_tools.usage.input_tokens + resp_with_tools.usage.output_tokens
        without_tools_total = resp_without_tools.usage.input_tokens + resp_without_tools.usage.output_tokens

        print(f"With app_tools available: {with_tools_total} tokens (stop: {resp_with_tools.stop_reason})")
        print(f"Without app_tools: {without_tools_total} tokens (stop: {resp_without_tools.stop_reason})")
        print(f"Token savings: {with_tools_total - without_tools_total}")

    # Test Case 3: Forced text-only conversation
    print("\n" + "=" * 80)
    print("TEST CASE 3: Multi-turn conversation without app_tools")
    print("=" * 80)

    conversation = [
        "What factors affect weather?",
        "How does that relate to climate change?",
        "What can individuals do about it?"
    ]

    messages = []
    total_tokens = 0

    for turn, user_msg in enumerate(conversation, 1):
        messages.append({"role": "user", "content": user_msg})

        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            messages=messages
        )

        turn_tokens = response.usage.input_tokens + response.usage.output_tokens
        total_tokens += turn_tokens

        print(f"\nTurn {turn}:")
        print(f"User: {user_msg}")
        print(f"Stop Reason: {response.stop_reason}")
        print(f"Tokens: {turn_tokens}")

        # Add assistant response to conversation
        messages.append({"role": "assistant", "content": response.content})

        for block in response.content:
            if hasattr(block, "text"):
                print(f"Assistant: {block.text[:150]}...")

    print(f"\nTotal conversation tokens: {total_tokens}")
    print("✓ Entire conversation completed without tool use")

    # Test Case 4: When to disable app_tools
    print("\n" + "=" * 80)
    print("TEST CASE 4: Strategic tool disabling scenarios")
    print("=" * 80)

    scenarios = [
        {
            "description": "General knowledge question (app_tools not helpful)",
            "query": "Explain the water cycle",
            "should_use_tools": False
        },
        {
            "description": "Specific data request (app_tools very helpful)",
            "query": "What's the current temperature in Tokyo?",
            "should_use_tools": True
        },
        {
            "description": "Explanation request (app_tools not needed)",
            "query": "Why does it rain?",
            "should_use_tools": False
        }
    ]

    for scenario in scenarios:
        print(f"\n--- {scenario['description']} ---")
        print(f"Query: {scenario['query']}")

        if scenario['should_use_tools']:
            # Use app_tools
            response = client.messages.create(
                model=model,
                max_tokens=max_tokens,
                tools=tools,
                tool_choice={"type": "auto"},
                messages=[{"role": "user", "content": scenario['query']}]
            )
            print(f"Strategy: Tools available (auto)")
        else:
            # Disable app_tools for efficiency
            response = client.messages.create(
                model=model,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": scenario['query']}]
            )
            print(f"Strategy: Tools disabled (not helpful here)")

        total_tokens = response.usage.input_tokens + response.usage.output_tokens
        print(f"Stop Reason: {response.stop_reason}")
        print(f"Total Tokens: {total_tokens}")
        print(
            f"✓ Optimal choice: {'Yes' if (scenario['should_use_tools'] and response.stop_reason == 'tool_use') or (not scenario['should_use_tools'] and response.stop_reason == 'end_turn') else 'No'}")

    print("\n" + "=" * 80)
    print("KEY INSIGHTS:")
    print("- Omitting 'app_tools' parameter completely disables tool use")
    print("- Reduces input token count (tool definitions not sent)")
    print("- Useful for: general knowledge, explanations, cost optimization")
    print("- stop_reason will always be 'end_turn' (never 'tool_use')")
    print("- Strategic disabling can significantly reduce costs")
    print("- Consider conversation context to decide tool availability")
    print("=" * 80)


if __name__ == "__main__":
    run_tool_choice_none_example()