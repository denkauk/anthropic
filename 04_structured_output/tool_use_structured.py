import os
import json
from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """Tool use (function calling) for structured outputs."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("TOOL USE - STRUCTURED FUNCTION CALLING")
    print("=" * 80)

    # Define app_tools
    tools = [
        {
            "name": "get_weather",
            "description": "Get current weather information for a specified location. Returns temperature, conditions, humidity, and wind speed.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "City and state/country, e.g., 'San Francisco, CA' or 'London, UK'"
                    },
                    "unit": {
                        "type": "string",
                        "enum": ["celsius", "fahrenheit"],
                        "description": "Temperature unit"
                    }
                },
                "required": ["location"]
            }
        },
        {
            "name": "search_database",
            "description": "Search a product database with filters",
            "input_schema": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query"
                    },
                    "category": {
                        "type": "string",
                        "description": "Product category filter"
                    },
                    "max_price": {
                        "type": "number",
                        "description": "Maximum price filter"
                    }
                },
                "required": ["query"]
            }
        }
    ]

    user_message = "What's the weather like in Tokyo? I need it in celsius."

    print(f"User Message: {user_message}\n")
    print(f"Available Tools: {len(tools)}")
    for tool in tools:
        print(f"  - {tool['name']}: {tool['description']}")

    print("\n" + "-" * 80)

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        tools=tools,
        messages=[{"role": "user", "content": user_message}]
    )

    print("CLAUDE'S RESPONSE:")
    print(f"Stop Reason: {response.stop_reason}")

    # Check if Claude wants to use a tools
    if response.stop_reason == "tool_use":
        print("\n✓ Tool use requested")

        for block in response.content:
            if block.type == "tool_use":
                print(f"\nTool Called: {block.name}")
                print(f"Tool Input:")
                print(json.dumps(block.input, indent=2))
                print(f"Tool Use ID: {block.id}")

                # Simulate tools execution
                if block.name == "get_weather":
                    simulated_result = {
                        "location": block.input["location"],
                        "temperature": 22,
                        "unit": block.input.get("unit", "celsius"),
                        "conditions": "Partly cloudy",
                        "humidity": 65,
                        "wind_speed": 12
                    }

                    print(f"\nSimulated Tool Result:")
                    print(json.dumps(simulated_result, indent=2))

                    # Continue conversation with tools result
                    print("\n" + "-" * 80)
                    print("CONTINUING CONVERSATION WITH TOOL RESULT")

                    follow_up_response = client.messages.create(
                        model="claude-haiku-4-5",
                        max_tokens=1024,
                        tools=tools,
                        messages=[
                            {"role": "user", "content": user_message},
                            {"role": "assistant", "content": response.content},
                            {
                                "role": "user",
                                "content": [
                                    {
                                        "type": "tool_result",
                                        "tool_use_id": block.id,
                                        "content": json.dumps(simulated_result)
                                    }
                                ]
                            }
                        ]
                    )

                    print(f"\nFinal Response to User:")
                    print(follow_up_response.content[0].text)

                    print("\n" + "-" * 80)
                    print("TOTAL TOKEN USAGE:")
                    print(
                        f"  Initial Request - Input: {response.usage.input_tokens}, Output: {response.usage.output_tokens}")
                    print(
                        f"  Follow-up - Input: {follow_up_response.usage.input_tokens}, Output: {follow_up_response.usage.output_tokens}")
                    print(
                        f"  Total: {response.usage.input_tokens + response.usage.output_tokens + follow_up_response.usage.input_tokens + follow_up_response.usage.output_tokens}")
    else:
        print(f"\nDirect response (no tools use):")
        print(response.content[0].text)

    print("\n" + "=" * 80)
    print("METADATA:")
    print(f"  Model: {response.model}")
    print(f"  Stop Reason: {response.stop_reason}")
    print("=" * 80)


if __name__ == "__main__":
    main()