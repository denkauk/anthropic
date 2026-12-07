"""
Sequential Tool Calls - Agentic Patterns

Demonstrates multi-turn tool execution patterns:
- Single tool, multiple calls
- Multiple app_tools, sequential execution
- Conditional tool chains
- Loop detection and limits

Use case:
- Agent-like behavior
- Complex task decomposition
- Multi-step data gathering
"""

import os
from dotenv import load_dotenv
import anthropic
from app_tools.weather_tools import (
    get_all_weather_tools,
    execute_weather_tool
)

load_dotenv()


def run_sequential_tool_calls_example():
    """
    Demonstrates sequential tool calling patterns.
    """
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    model = "claude-haiku-4-5"
    max_tokens = 2048
    tools = get_all_weather_tools()

    # Test Case 1: Single query requiring multiple sequential tool calls
    print("=" * 80)
    print("TEST CASE 1: Complex query requiring multiple tool calls")
    print("=" * 80)

    user_query = "Compare the weather and air quality between San Francisco and Los Angeles"

    print(f"\nUser: {user_query}")
    print("\nExpected: Multiple tool calls for different cities\n")

    messages = [{"role": "user", "content": user_query}]

    all_tool_calls = []
    total_input_tokens = 0
    total_output_tokens = 0
    max_iterations = 10

    for iteration in range(max_iterations):
        print(f"--- Iteration {iteration + 1} ---")

        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            tool_choice={"type": "auto"},
            messages=messages
        )

        total_input_tokens += response.usage.input_tokens
        total_output_tokens += response.usage.output_tokens

        print(f"Stop Reason: {response.stop_reason}")
        print(f"Input Tokens: {response.usage.input_tokens}")
        print(f"Output Tokens: {response.usage.output_tokens}")

        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})

            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    all_tool_calls.append({
                        "iteration": iteration + 1,
                        "tool": block.name,
                        "input": block.input
                    })
                    print(f"  Tool: {block.name}")
                    print(f"  Input: {block.input}")

                    result = execute_weather_tool(block.name, block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result
                    })

            messages.append({"role": "user", "content": tool_results})

        elif response.stop_reason == "end_turn":
            print("\n✓ Claude completed task")
            for block in response.content:
                if hasattr(block, "text"):
                    print(f"\nFinal Response:\n{block.text}")
            break

    print(f"\n--- Execution Summary ---")
    print(f"Total iterations: {iteration + 1}")
    print(f"Total tool calls: {len(all_tool_calls)}")
    print(f"Total input tokens: {total_input_tokens}")
    print(f"Total output tokens: {total_output_tokens}")
    print(f"Total tokens: {total_input_tokens + total_output_tokens}")

    print(f"\nTool call sequence:")
    for call in all_tool_calls:
        print(f"  {call['iteration']}. {call['tool']} - {call['input'].get('location', 'N/A')}")

    # Test Case 2: Conditional tool chaining
    print("\n" + "=" * 80)
    print("TEST CASE 2: Conditional tool execution based on results")
    print("=" * 80)

    query_2 = "Get weather for Portland. If air quality is concerning, also check forecast."

    print(f"\nUser: {query_2}")
    print("Testing: Conditional logic in tool selection\n")

    messages_2 = [{"role": "user", "content": query_2}]
    tool_sequence = []

    for iteration in range(max_iterations):
        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            tool_choice={"type": "auto"},
            messages=messages_2
        )

        print(f"Iteration {iteration + 1}: {response.stop_reason}")

        if response.stop_reason == "tool_use":
            messages_2.append({"role": "assistant", "content": response.content})

            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    tool_sequence.append(block.name)
                    print(f"  → {block.name}")

                    result = execute_weather_tool(block.name, block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result
                    })

            messages_2.append({"role": "user", "content": tool_results})

        elif response.stop_reason == "end_turn":
            break

    print(f"\nTool execution sequence: {' → '.join(tool_sequence)}")

    # Test Case 3: Parallel data gathering
    print("\n" + "=" * 80)
    print("TEST CASE 3: Gathering data from multiple locations")
    print("=" * 80)

    locations = ["New York", "Chicago", "Houston"]
    query_3 = f"Get current weather for {', '.join(locations)}"

    print(f"\nUser: {query_3}")
    print(f"Locations: {len(locations)}\n")

    messages_3 = [{"role": "user", "content": query_3}]
    location_calls = {loc: [] for loc in locations}

    iteration_count = 0
    for iteration in range(max_iterations):
        iteration_count = iteration + 1

        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            tool_choice={"type": "auto"},
            messages=messages_3
        )

        print(f"Iteration {iteration + 1}:")

        if response.stop_reason == "tool_use":
            messages_3.append({"role": "assistant", "content": response.content})

            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    location = block.input.get("location", "")
                    for loc in locations:
                        if loc.lower() in location.lower():
                            location_calls[loc].append(block.name)

                    print(f"  {block.name} for {location}")

                    result = execute_weather_tool(block.name, block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result
                    })

            messages_3.append({"role": "user", "content": tool_results})

        elif response.stop_reason == "end_turn":
            break

    print(f"\n--- Coverage Analysis ---")
    for loc in locations:
        calls = location_calls[loc]
        print(f"{loc}: {len(calls)} call(s) - {calls if calls else 'None'}")

    total_location_calls = sum(len(calls) for calls in location_calls.values())
    print(f"Total calls: {total_location_calls}")
    print(f"Iterations needed: {iteration_count}")

    # Test Case 4: Loop limit protection
    print("\n" + "=" * 80)
    print("TEST CASE 4: Protection against infinite loops")
    print("=" * 80)

    query_4 = "Keep checking weather for Seattle until you find perfect conditions"

    print(f"\nUser: {query_4}")
    print("(Intentionally ambiguous to test loop limits)\n")

    messages_4 = [{"role": "user", "content": query_4}]
    loop_limit = 5
    loop_count = 0

    for iteration in range(loop_limit):
        loop_count = iteration + 1

        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            tool_choice={"type": "auto"},
            messages=messages_4
        )

        print(f"Iteration {iteration + 1}/{loop_limit}: {response.stop_reason}")

        if response.stop_reason == "tool_use":
            messages_4.append({"role": "assistant", "content": response.content})

            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    print(f"  Tool: {block.name}")
                    result = execute_weather_tool(block.name, block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result
                    })

            messages_4.append({"role": "user", "content": tool_results})

        elif response.stop_reason == "end_turn":
            print("✓ Claude naturally concluded")
            break

    if loop_count >= loop_limit:
        print(f"\n⚠️  Loop limit reached ({loop_limit} iterations)")
        print("Adding explicit termination message")

        messages_4.append({
            "role": "user",
            "content": "Please provide your final answer based on the data collected."
        })

        final_response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            messages=messages_4
        )

        for block in final_response.content:
            if hasattr(block, "text"):
                print(f"\nForced conclusion: {block.text[:200]}...")

    # Test Case 5: Tool call efficiency analysis
    print("\n" + "=" * 80)
    print("TEST CASE 5: Efficiency comparison - auto vs forced sequence")
    print("=" * 80)

    efficiency_query = "Weather conditions in Austin"

    # Auto approach
    print("\n--- AUTO approach ---")
    messages_auto = [{"role": "user", "content": efficiency_query}]
    auto_calls = 0
    auto_tokens = 0

    for _ in range(max_iterations):
        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            tool_choice={"type": "auto"},
            messages=messages_auto
        )

        auto_tokens += response.usage.input_tokens + response.usage.output_tokens

        if response.stop_reason == "tool_use":
            messages_auto.append({"role": "assistant", "content": response.content})
            tool_results = []

            for block in response.content:
                if block.type == "tool_use":
                    auto_calls += 1
                    result = execute_weather_tool(block.name, block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result
                    })

            messages_auto.append({"role": "user", "content": tool_results})
        else:
            break

    # Forced sequence approach
    print("\n--- FORCED sequence approach ---")
    forced_sequence = ["get_weather", "get_air_quality", "get_forecast"]
    forced_tokens = 0

    messages_forced = [{"role": "user", "content": efficiency_query}]

    for tool_name in forced_sequence:
        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            tool_choice={"type": "tool", "name": tool_name},
            messages=messages_forced
        )

        forced_tokens += response.usage.input_tokens + response.usage.output_tokens
        messages_forced.append({"role": "assistant", "content": response.content})

        for block in response.content:
            if block.type == "tool_use":
                result = execute_weather_tool(block.name, block.input)
                messages_forced.append({
                    "role": "user",
                    "content": [{
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result
                    }]
                })

    print(f"\n--- Efficiency Comparison ---")
    print(f"Auto: {auto_calls} tool calls, {auto_tokens} tokens")
    print(f"Forced: {len(forced_sequence)} tool calls, {forced_tokens} tokens")
    print(f"Token difference: {abs(auto_tokens - forced_tokens)}")
    print(f"More efficient: {'Auto' if auto_tokens < forced_tokens else 'Forced'}")

    print("\n" + "=" * 80)
    print("KEY INSIGHTS:")
    print("- Sequential tool calls enable complex task decomposition")
    print("- Claude can intelligently chain app_tools based on results")
    print("- Always implement iteration limits to prevent infinite loops")
    print("- stop_reason 'tool_use' indicates more calls needed")
    print("- stop_reason 'end_turn' signals task completion")
    print("- Token costs accumulate across iterations")
    print("- Auto mode typically more efficient than exhaustive forced sequences")
    print("=" * 80)


if __name__ == "__main__":
    run_sequential_tool_calls_example()