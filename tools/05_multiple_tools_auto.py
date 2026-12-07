"""
Multiple Tools with AUTO

Demonstrates Claude's decision-making with multiple app_tools available.
Claude intelligently selects the most appropriate tool(s) or responds directly.

Use case:
- Rich tool ecosystems
- Smart assistants with multiple capabilities
- Context-aware tool selection
"""

import os
from dotenv import load_dotenv
import anthropic
from app_tools.weather_tools import (
    get_all_weather_tools,
    execute_weather_tool
)

load_dotenv()


def run_multiple_tools_auto_example():
    """
    Demonstrates Claude's intelligent tool selection with multiple app_tools available.
    """
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    model = "claude-haiku-4-5"
    max_tokens = 1024
    tools = get_all_weather_tools()  # get_weather, get_forecast, get_air_quality

    print("=" * 80)
    print(f"Available Tools: {len(tools)}")
    for tool in tools:
        print(f"  - {tool['name']}: {tool['description']}")
    print("=" * 80)

    # Test Case 1: Query best suited for get_weather
    print("\n" + "=" * 80)
    print("TEST CASE 1: Query for current conditions (should pick get_weather)")
    print("=" * 80)

    user_message_1 = "What's the current temperature in Denver?"

    response_1 = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        tool_choice={"type": "auto"},
        messages=[{"role": "user", "content": user_message_1}]
    )

    print(f"\nUser: {user_message_1}")
    print(f"Stop Reason: {response_1.stop_reason}")
    print(f"Input Tokens: {response_1.usage.input_tokens}")
    print(f"Output Tokens: {response_1.usage.output_tokens}")

    if response_1.stop_reason == "tool_use":
        for block in response_1.content:
            if block.type == "tool_use":
                print(f"\n✓ Claude selected: {block.name}")
                print(f"Reasoning: Best tool for current conditions")
                print(f"Input: {block.input}")

    # Test Case 2: Query best suited for get_forecast
    print("\n" + "=" * 80)
    print("TEST CASE 2: Query for future conditions (should pick get_forecast)")
    print("=" * 80)

    user_message_2 = "What will the weather be like in Miami this week?"

    response_2 = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        tool_choice={"type": "auto"},
        messages=[{"role": "user", "content": user_message_2}]
    )

    print(f"\nUser: {user_message_2}")
    print(f"Stop Reason: {response_2.stop_reason}")
    print(f"Input Tokens: {response_2.usage.input_tokens}")
    print(f"Output Tokens: {response_2.usage.output_tokens}")

    if response_2.stop_reason == "tool_use":
        for block in response_2.content:
            if block.type == "tool_use":
                print(f"\n✓ Claude selected: {block.name}")
                print(f"Reasoning: Best tool for forecast data")
                print(f"Input: {block.input}")

    # Test Case 3: Query best suited for get_air_quality
    print("\n" + "=" * 80)
    print("TEST CASE 3: Query for air quality (should pick get_air_quality)")
    print("=" * 80)

    user_message_3 = "Is the air quality safe for outdoor exercise in Los Angeles today?"

    response_3 = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        tool_choice={"type": "auto"},
        messages=[{"role": "user", "content": user_message_3}]
    )

    print(f"\nUser: {user_message_3}")
    print(f"Stop Reason: {response_3.stop_reason}")
    print(f"Input Tokens: {response_3.usage.input_tokens}")
    print(f"Output Tokens: {response_3.usage.output_tokens}")

    if response_3.stop_reason == "tool_use":
        for block in response_3.content:
            if block.type == "tool_use":
                print(f"\n✓ Claude selected: {block.name}")
                print(f"Reasoning: Best tool for air quality data")
                print(f"Input: {block.input}")

    # Test Case 4: Ambiguous query requiring multiple tool calls
    print("\n" + "=" * 80)
    print("TEST CASE 4: Complex query potentially needing multiple app_tools")
    print("=" * 80)

    user_message_4 = "I'm planning outdoor activities in Seattle tomorrow. Give me complete conditions."

    messages = [{"role": "user", "content": user_message_4}]

    print(f"\nUser: {user_message_4}")

    tool_calls_made = []
    max_iterations = 5
    iteration = 0
    total_input_tokens = 0
    total_output_tokens = 0

    while iteration < max_iterations:
        iteration += 1

        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            tool_choice={"type": "auto"},
            messages=messages
        )

        total_input_tokens += response.usage.input_tokens
        total_output_tokens += response.usage.output_tokens

        print(f"\n--- Iteration {iteration} ---")
        print(f"Stop Reason: {response.stop_reason}")
        print(f"Input Tokens: {response.usage.input_tokens}")
        print(f"Output Tokens: {response.usage.output_tokens}")

        if response.stop_reason == "tool_use":
            # Process tool calls
            messages.append({"role": "assistant", "content": response.content})

            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    tool_calls_made.append(block.name)
                    print(f"Tool called: {block.name}")
                    print(f"Input: {block.input}")

                    result = execute_weather_tool(block.name, block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result
                    })

            messages.append({"role": "user", "content": tool_results})

        elif response.stop_reason == "end_turn":
            print("\n✓ Claude finished with final response")
            for block in response.content:
                if hasattr(block, "text"):
                    print(f"\nFinal answer: {block.text}")
            break

    print(f"\n--- Summary ---")
    print(f"Total app_tools called: {len(tool_calls_made)}")
    print(f"Tools: {', '.join(tool_calls_made)}")
    print(f"Total iterations: {iteration}")
    print(f"Total input tokens: {total_input_tokens}")
    print(f"Total output tokens: {total_output_tokens}")
    print(f"Total tokens: {total_input_tokens + total_output_tokens}")

    # Test Case 5: Query that needs no app_tools
    print("\n" + "=" * 80)
    print("TEST CASE 5: Query where no tool is appropriate")
    print("=" * 80)

    user_message_5 = "Explain how weather forecasting works"

    response_5 = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        tool_choice={"type": "auto"},
        messages=[{"role": "user", "content": user_message_5}]
    )

    print(f"\nUser: {user_message_5}")
    print(f"Stop Reason: {response_5.stop_reason}")
    print(f"Input Tokens: {response_5.usage.input_tokens}")
    print(f"Output Tokens: {response_5.usage.output_tokens}")

    if response_5.stop_reason == "end_turn":
        print("\n✓ Claude correctly chose NOT to use app_tools")
        print("Reasoning: Query asks for explanation, not data")
        for block in response_5.content:
            if hasattr(block, "text"):
                print(f"\nResponse: {block.text[:200]}...")

    # Test Case 6: Tool selection accuracy analysis
    print("\n" + "=" * 80)
    print("TEST CASE 6: Tool selection accuracy with varied queries")
    print("=" * 80)

    test_cases = [
        ("Current temp in Boston", "get_weather"),
        ("5-day forecast for Chicago", "get_forecast"),
        ("Air pollution in Beijing", "get_air_quality"),
        ("Should I worry about air quality in Phoenix?", "get_air_quality"),
        ("Will it rain in Portland next week?", "get_forecast"),
        ("How hot is it right now in Austin?", "get_weather"),
    ]

    correct_selections = 0
    total_tests = len(test_cases)

    for query, expected_tool in test_cases:
        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            tool_choice={"type": "auto"},
            messages=[{"role": "user", "content": query}]
        )

        selected_tool = None
        for block in response.content:
            if block.type == "tool_use":
                selected_tool = block.name
                break

        is_correct = selected_tool == expected_tool
        correct_selections += 1 if is_correct else 0

        print(f"\nQuery: {query}")
        print(f"Expected: {expected_tool}")
        print(f"Selected: {selected_tool}")
        print(f"✓ Correct" if is_correct else "✗ Incorrect")

    accuracy = (correct_selections / total_tests) * 100
    print(f"\n--- Tool Selection Accuracy ---")
    print(f"Correct: {correct_selections}/{total_tests}")
    print(f"Accuracy: {accuracy:.1f}%")

    print("\n" + "=" * 80)
    print("KEY INSIGHTS:")
    print("- Claude intelligently selects most appropriate tool from multiple options")
    print("- 'auto' enables context-aware tool selection")
    print("- Claude can make multiple tool calls in sequence")
    print("- Claude knows when NOT to use app_tools")
    print("- Tool descriptions heavily influence selection accuracy")
    print("- More app_tools = higher input token cost (all definitions sent)")
    print("=" * 80)


if __name__ == "__main__":
    run_multiple_tools_auto_example()