"""
Tool Choice: AUTO (Default Behavior)

This demonstrates the default 'auto' tool_choice where Claude decides:
- Whether to use a tools or respond directly
- Which tools to use (if multiple are available)

Use case: Conversational interfaces where tools use is optional.
"""

import os
from dotenv import load_dotenv
import anthropic
from app_tools.weather_tools import (
    get_weather_tool_definition,
    execute_weather_tool
)

load_dotenv()


def run_auto_tool_choice_example():
    """
    Demonstrates 'auto' tool_choice with various prompts.
    Claude autonomously decides whether to use app_tools.
    """
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    model = "claude-haiku-4-5"
    max_tokens = 1024
    tools = [get_weather_tool_definition()]

    # Test Case 1: Prompt that should trigger tool use
    print("=" * 80)
    print("TEST CASE 1: Prompt requiring tool use (auto should call tool)")
    print("=" * 80)

    user_message_1 = "What's the weather like in San Francisco?"

    response_1 = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        tool_choice={"type": "auto"},  # Explicit auto
        messages=[{"role": "user", "content": user_message_1}]
    )

    print(f"\nUser: {user_message_1}")
    print(f"\nStop Reason: {response_1.stop_reason}")
    print(f"Input Tokens: {response_1.usage.input_tokens}")
    print(f"Output Tokens: {response_1.usage.output_tokens}")

    if response_1.stop_reason == "tool_use":
        for block in response_1.content:
            if block.type == "tool_use":
                print(f"\nClaude called tool: {block.name}")
                print(f"Tool input: {block.input}")

                # Execute the tool
                tool_result = execute_weather_tool(block.name, block.input)
                print(f"Tool result: {tool_result}")

                # Continue conversation with tool result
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
                print(f"Final Input Tokens: {response_2.usage.input_tokens}")
                print(f"Final Output Tokens: {response_2.usage.output_tokens}")

                for final_block in response_2.content:
                    if hasattr(final_block, "text"):
                        print(f"\nClaude's response: {final_block.text}")

    # Test Case 2: Prompt that should NOT trigger tool use
    print("\n" + "=" * 80)
    print("TEST CASE 2: General prompt (auto should respond directly)")
    print("=" * 80)

    user_message_2 = "What is the capital of France?"

    response_3 = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        tool_choice={"type": "auto"},
        messages=[{"role": "user", "content": user_message_2}]
    )

    print(f"\nUser: {user_message_2}")
    print(f"Stop Reason: {response_3.stop_reason}")
    print(f"Input Tokens: {response_3.usage.input_tokens}")
    print(f"Output Tokens: {response_3.usage.output_tokens}")

    for block in response_3.content:
        if hasattr(block, "text"):
            print(f"\nClaude's response: {block.text}")

    # Test Case 3: Ambiguous prompt (auto makes intelligent decision)
    print("\n" + "=" * 80)
    print("TEST CASE 3: Ambiguous prompt (auto decides based on context)")
    print("=" * 80)

    user_message_3 = "I'm planning a trip to New York tomorrow. Any advice?"

    response_4 = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        tool_choice={"type": "auto"},
        messages=[{"role": "user", "content": user_message_3}]
    )

    print(f"\nUser: {user_message_3}")
    print(f"Stop Reason: {response_4.stop_reason}")
    print(f"Input Tokens: {response_4.usage.input_tokens}")
    print(f"Output Tokens: {response_4.usage.output_tokens}")

    for block in response_4.content:
        if block.type == "tool_use":
            print(f"\nClaude decided to call tool: {block.name}")
            print(f"Tool input: {block.input}")
        elif hasattr(block, "text"):
            print(f"\nClaude's text: {block.text}")

    print("\n" + "=" * 80)
    print("KEY INSIGHTS:")
    print("- 'auto' allows Claude to decide when app_tools are necessary")
    print("- stop_reason will be 'tool_use' when app_tools are called")
    print("- stop_reason will be 'end_turn' for direct responses")
    print("- Optimal for conversational interfaces with optional tool use")
    print("=" * 80)


if __name__ == "__main__":
    run_auto_tool_choice_example()