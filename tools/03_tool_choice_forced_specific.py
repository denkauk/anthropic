"""
Tool Choice: FORCED SPECIFIC TOOL

Forces Claude to call a specific named tool.
Most deterministic option - guarantees exact tool execution.

Use case:
- Deterministic workflows
- Required validation steps
- Specific API calls in multi-step processes
- Testing and debugging
"""

import os
from dotenv import load_dotenv
import anthropic
import json
from app_tools.weather_tools import (
    get_all_weather_tools,
    execute_weather_tool
)

load_dotenv()


def run_forced_specific_tool_example():
    """
    Demonstrates forcing Claude to use a specific tool by name.
    """
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    model = "claude-haiku-4-5"
    max_tokens = 1024
    tools = get_all_weather_tools()

    # Test Case 1: Force specific tool (get_weather)
    print("=" * 80)
    print("TEST CASE 1: Force specific tool - get_weather")
    print("=" * 80)

    user_message_1 = "What's happening in Chicago?"

    response_1 = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        tool_choice={"type": "tool", "name": "get_weather"},
        messages=[{"role": "user", "content": user_message_1}]
    )

    print(f"\nUser: {user_message_1}")
    print(f"Forced tool: get_weather")
    print(f"Stop Reason: {response_1.stop_reason}")
    print(f"Input Tokens: {response_1.usage.input_tokens}")
    print(f"Output Tokens: {response_1.usage.output_tokens}")

    tool_calls = []
    tool_results = []

    for block in response_1.content:
        if block.type == "tool_use":
            tool_calls.append(block.name)
            print(f"\n✓ Tool called: {block.name}")
            print(f"Tool input: {block.input}")

            tool_result_content = execute_weather_tool(block.name, block.input)

            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": tool_result_content
            })

    # Complete the conversation with all tool results
    response_2 = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        messages=[
            {"role": "user", "content": user_message_1},
            {"role": "assistant", "content": response_1.content},
            {"role": "user", "content": tool_results}
        ]
    )

    print(f"\nCumulative Input Tokens: {response_2.usage.input_tokens}")
    print(f"Cumulative Output Tokens: {response_2.usage.output_tokens}")

    for final_block in response_2.content:
        if hasattr(final_block, "text"):
            print(f"\nFinal response: {final_block.text}")

    assert "get_weather" in tool_calls, "Forced tool was not called!"
    print("\n✓ Assertion passed: Correct tool was forced")

    # Test Case 2: Force different tool (get_forecast)
    print("\n" + "=" * 80)
    print("TEST CASE 2: Force specific tool - get_forecast")
    print("=" * 80)

    user_message_2 = "Tell me about Los Angeles"

    response_3 = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        tool_choice={"type": "tool", "name": "get_forecast"},
        messages=[{"role": "user", "content": user_message_2}]
    )

    print(f"\nUser: {user_message_2}")
    print(f"Forced tool: get_forecast")
    print(f"Stop Reason: {response_3.stop_reason}")
    print(f"Input Tokens: {response_3.usage.input_tokens}")
    print(f"Output Tokens: {response_3.usage.output_tokens}")

    for block in response_3.content:
        if block.type == "tool_use":
            print(f"\n✓ Tool called: {block.name}")
            print(f"Tool input: {block.input}")
            print("\n⚠️  Note: Even though query was general, specific tool was forced")

    # Test Case 3: Deterministic workflow simulation
    print("\n" + "=" * 80)
    print("TEST CASE 3: Deterministic workflow - sequential forced tools")
    print("=" * 80)

    workflow_steps = [
        ("get_weather", "Check current conditions for Miami"),
        ("get_forecast", "Get forecast for Miami"),
        ("get_air_quality", "Check air quality in Miami")
    ]

    user_query = "I need complete weather information for Miami"

    # Initialize conversation with user query
    conversation_history = [{"role": "user", "content": user_query}]

    total_input_tokens = 0
    total_output_tokens = 0

    print(f"\nUser: {user_query}")
    print("\nExecuting deterministic workflow:")

    for step_num, (tool_name, step_message) in enumerate(workflow_steps, 1):
        print(f"\n--- Step {step_num}: Force {tool_name} ---")

        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            tool_choice={"type": "tool", "name": tool_name},
            messages=conversation_history
        )

        total_input_tokens += response.usage.input_tokens
        total_output_tokens += response.usage.output_tokens

        print(f"Stop Reason: {response.stop_reason}")
        print(f"Step Input Tokens: {response.usage.input_tokens}")
        print(f"Step Output Tokens: {response.usage.output_tokens}")

        # Collect all tool results from this response
        step_tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                print(f"✓ Executed: {block.name}")
                print(f"Input: {block.input}")

                tool_result_content = execute_weather_tool(block.name, block.input)

                step_tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": tool_result_content
                })

        # Add assistant response to conversation
        conversation_history.append({"role": "assistant", "content": response.content})

        # Add all tool results to conversation
        if step_tool_results:
            conversation_history.append({"role": "user", "content": step_tool_results})

    # Final summary
    print(f"\n--- Workflow Complete ---")
    print(f"Total steps: {len(workflow_steps)}")
    print(f"Total input tokens: {total_input_tokens}")
    print(f"Total output tokens: {total_output_tokens}")
    print(f"Total tokens: {total_input_tokens + total_output_tokens}")

    # Get final synthesis
    final_response = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        messages=conversation_history + [
            {"role": "user", "content": "Please summarize all the weather information"}
        ]
    )

    print(f"\nFinal synthesis tokens: {final_response.usage.input_tokens + final_response.usage.output_tokens}")

    for block in final_response.content:
        if hasattr(block, "text"):
            print(f"\nComplete summary:\n{block.text}")

    # Test Case 4: Cost comparison
    print("\n" + "=" * 80)
    print("TEST CASE 4: Cost analysis - forced vs auto")
    print("=" * 80)

    test_query = "What's the weather in Portland?"

    # Forced approach
    response_forced = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        tool_choice={"type": "tool", "name": "get_weather"},
        messages=[{"role": "user", "content": test_query}]
    )

    forced_tokens = response_forced.usage.input_tokens + response_forced.usage.output_tokens

    # Auto approach
    response_auto = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        tool_choice={"type": "auto"},
        messages=[{"role": "user", "content": test_query}]
    )

    auto_tokens = response_auto.usage.input_tokens + response_auto.usage.output_tokens

    print(f"\nQuery: {test_query}")
    print(f"\nForced specific tool:")
    print(f"  - Input: {response_forced.usage.input_tokens}")
    print(f"  - Output: {response_forced.usage.output_tokens}")
    print(f"  - Total: {forced_tokens}")
    print(f"  - Stop reason: {response_forced.stop_reason}")

    print(f"\nAuto mode:")
    print(f"  - Input: {response_auto.usage.input_tokens}")
    print(f"  - Output: {response_auto.usage.output_tokens}")
    print(f"  - Total: {auto_tokens}")
    print(f"  - Stop reason: {response_auto.stop_reason}")

    print(f"\nToken difference: {abs(forced_tokens - auto_tokens)}")

    print("\n" + "=" * 80)
    print("KEY INSIGHTS:")
    print("- Forced specific tool provides 100% deterministic behavior")
    print("- Ideal for: testing, debugging, required validation, multi-step workflows")
    print("- stop_reason is always 'tool_use'")
    print("- Enables predictable token usage for cost estimation")
    print("- Can force tools even when not contextually appropriate")
    print("- Most restrictive but most controllable option")
    print("=" * 80)


if __name__ == "__main__":
    run_forced_specific_tool_example()