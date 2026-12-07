"""
Tool Choice: ANY

Forces Claude to use at least one tool before responding.
Claude CANNOT respond with just text - must call a tool.

Use case:
- Structured data extraction
- Guaranteed API calls
- Function orchestration where tool execution is mandatory
"""

import os
from dotenv import load_dotenv
import anthropic
from app_tools.weather_tools import (
    get_all_weather_tools,
    execute_weather_tool
)

load_dotenv()


def run_any_tool_choice_example():
    """
    Demonstrates 'any' tool_choice forcing tool execution.
    """
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    model = "claude-haiku-4-5"
    max_tokens = 1024
    tools = get_all_weather_tools()

    # Test Case 1: Direct weather query with 'any'
    print("=" * 80)
    print("TEST CASE 1: Direct query with tool_choice='any'")
    print("=" * 80)

    user_message_1 = "What's the weather in Boston?"

    response_1 = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        tool_choice={"type": "any"},
        messages=[{"role": "user", "content": user_message_1}]
    )

    print(f"\nUser: {user_message_1}")
    print(f"Stop Reason: {response_1.stop_reason}")
    print(f"Input Tokens: {response_1.usage.input_tokens}")
    print(f"Output Tokens: {response_1.usage.output_tokens}")

    if response_1.stop_reason == "tool_use":
        print("\n✓ Claude was FORCED to use a tool (cannot respond directly)")

        for block in response_1.content:
            if block.type == "tool_use":
                print(f"\nTool called: {block.name}")
                print(f"Tool input: {block.input}")

                tool_result = execute_weather_tool(block.name, block.input)
                print(f"Tool result: {tool_result}")

                # Get final response
                response_2 = client.messages.create(
                    model=model,
                    max_tokens=max_tokens,
                    tools=tools,
                    messages=[
                        {"role": "user", "content": user_message_1},
                        {"role": "assistant", "content": response_1.content},
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "tool_result",
                                    "tool_use_id": block.id,
                                    "content": tool_result
                                }
                            ]
                        }
                    ]
                )

                print(f"\nFinal Stop Reason: {response_2.stop_reason}")
                print(f"Total Input Tokens: {response_2.usage.input_tokens}")
                print(f"Total Output Tokens: {response_2.usage.output_tokens}")

                for final_block in response_2.content:
                    if hasattr(final_block, "text"):
                        print(f"\nFinal response: {final_block.text}")

    # Test Case 2: Query that normally wouldn't need a tool
    print("\n" + "=" * 80)
    print("TEST CASE 2: Non-weather query with 'any' (forces tool use)")
    print("=" * 80)

    user_message_2 = "Tell me about Paris"

    response_3 = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        tool_choice={"type": "any"},
        messages=[{"role": "user", "content": user_message_2}]
    )

    print(f"\nUser: {user_message_2}")
    print(f"Stop Reason: {response_3.stop_reason}")
    print(f"Input Tokens: {response_3.usage.input_tokens}")
    print(f"Output Tokens: {response_3.usage.output_tokens}")

    print("\n⚠️  Even though the query isn't about weather, 'any' forces a tool call")

    for block in response_3.content:
        if block.type == "tool_use":
            print(f"\nClaude called: {block.name}")
            print(f"With input: {block.input}")
            print("(Claude tries to make the best of the forced tool requirement)")

    # Test Case 3: Structured data extraction use case
    print("\n" + "=" * 80)
    print("TEST CASE 3: Structured extraction (ideal use of 'any')")
    print("=" * 80)

    user_message_3 = "I need the current weather data for Seattle in JSON format"

    response_4 = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        tool_choice={"type": "any"},
        messages=[{"role": "user", "content": user_message_3}]
    )

    print(f"\nUser: {user_message_3}")
    print(f"Stop Reason: {response_4.stop_reason}")
    print(f"Input Tokens: {response_4.usage.input_tokens}")
    print(f"Output Tokens: {response_4.usage.output_tokens}")

    for block in response_4.content:
        if block.type == "tool_use":
            print(f"\nTool: {block.name}")
            print(f"Input: {block.input}")

            tool_result = execute_weather_tool(block.name, block.input)
            print(f"\n✓ Guaranteed structured output: {tool_result}")

    # Test Case 4: Comparing token usage with multiple app_tools
    print("\n" + "=" * 80)
    print("TEST CASE 4: Multiple app_tools available - Claude chooses one")
    print("=" * 80)

    user_message_4 = "Check weather conditions for a hiking trip in Denver"

    response_5 = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        tool_choice={"type": "any"},
        messages=[{"role": "user", "content": user_message_4}]
    )

    print(f"\nUser: {user_message_4}")
    print(f"Available app_tools: {len(tools)}")
    print(f"Stop Reason: {response_5.stop_reason}")
    print(f"Input Tokens: {response_5.usage.input_tokens}")
    print(f"Output Tokens: {response_5.usage.output_tokens}")

    tools_called = []
    for block in response_5.content:
        if block.type == "tool_use":
            tools_called.append(block.name)
            print(f"\nTool selected: {block.name}")

    print(f"\nTotal app_tools called: {len(tools_called)}")

    print("\n" + "=" * 80)
    print("KEY INSIGHTS:")
    print("- 'any' GUARANTEES at least one tool call")
    print("- stop_reason is always 'tool_use' on first response")
    print("- Ideal for: data extraction, API orchestration, structured outputs")
    print("- NOT ideal for: conversational flows, optional tool use")
    print("- Claude intelligently selects most appropriate tool from available set")
    print("=" * 80)


if __name__ == "__main__":
    run_any_tool_choice_example()