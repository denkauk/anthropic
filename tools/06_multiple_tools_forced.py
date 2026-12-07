"""
Multiple Tools with FORCED Choice

Compares forcing specific app_tools vs 'any' with multiple app_tools available.
Demonstrates explicit control over tool selection in multi-tool scenarios.

Use case:
- Deterministic multi-step workflows
- Testing specific tool paths
- Required tool execution order
"""

import os
from dotenv import load_dotenv
import anthropic
from app_tools.weather_tools import (
    get_all_weather_tools,
    execute_weather_tool
)

load_dotenv()


def run_multiple_tools_forced_example():
    """
    Demonstrates forcing specific app_tools with multiple app_tools available.
    """
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    model = "claude-haiku-4-5"
    max_tokens = 1024
    tools = get_all_weather_tools()

    print("=" * 80)
    print(f"Available Tools: {len(tools)}")
    for tool in tools:
        print(f"  - {tool['name']}")
    print("=" * 80)

    # Test Case 1: Force each tool individually with same query
    print("\n" + "=" * 80)
    print("TEST CASE 1: Same query with different forced app_tools")
    print("=" * 80)

    query = "Tell me about conditions in San Francisco"

    for tool in tools:
        tool_name = tool['name']
        print(f"\n--- Forcing: {tool_name} ---")

        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            tool_choice={"type": "tool", "name": tool_name},
            messages=[{"role": "user", "content": query}]
        )

        print(f"Stop Reason: {response.stop_reason}")
        print(f"Input Tokens: {response.usage.input_tokens}")
        print(f"Output Tokens: {response.usage.output_tokens}")

        for block in response.content:
            if block.type == "tool_use":
                print(f"✓ Called: {block.name}")
                print(f"Input: {block.input}")

    # Test Case 2: 'any' vs specific forced tool
    print("\n" + "=" * 80)
    print("TEST CASE 2: Compare 'any' vs forced specific tool")
    print("=" * 80)

    query_2 = "Weather information for Chicago"

    # Using 'any' - Claude chooses
    print("\n--- Using tool_choice='any' ---")
    response_any = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        tool_choice={"type": "any"},
        messages=[{"role": "user", "content": query_2}]
    )

    print(f"Stop Reason: {response_any.stop_reason}")
    print(f"Tokens: {response_any.usage.input_tokens + response_any.usage.output_tokens}")

    any_tool_used = None
    for block in response_any.content:
        if block.type == "tool_use":
            any_tool_used = block.name
            print(f"Claude chose: {block.name}")
            print(f"Input: {block.input}")

    # Force different tool
    forced_tool = "get_forecast" if any_tool_used != "get_forecast" else "get_weather"

    print(f"\n--- Forcing: {forced_tool} ---")
    response_forced = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        tool_choice={"type": "tool", "name": forced_tool},
        messages=[{"role": "user", "content": query_2}]
    )

    print(f"Stop Reason: {response_forced.stop_reason}")
    print(f"Tokens: {response_forced.usage.input_tokens + response_forced.usage.output_tokens}")

    for block in response_forced.content:
        if block.type == "tool_use":
            print(f"Forced: {block.name}")
            print(f"Input: {block.input}")

    print(f"\nComparison:")
    print(f"  'any' selected: {any_tool_used}")
    print(f"  Forced: {forced_tool}")
    print(f"  Different choice: {any_tool_used != forced_tool}")

    # Test Case 3: Orchestrated multi-step workflow
    print("\n" + "=" * 80)
    print("TEST CASE 3: Orchestrated workflow with forced sequence")
    print("=" * 80)

    location = "Seattle"
    workflow = [
        ("get_weather", f"Current conditions in {location}"),
        ("get_air_quality", f"Air quality in {location}"),
        ("get_forecast", f"Forecast for {location}")
    ]

    print(f"\nExecuting deterministic workflow for {location}:")
    print(f"Steps: {' -> '.join([tool for tool, _ in workflow])}")

    conversation = []
    initial_query = f"I need complete environmental data for {location}"
    conversation.append({"role": "user", "content": initial_query})

    total_tokens = 0
    results = {}

    for step_num, (tool_name, context) in enumerate(workflow, 1):
        print(f"\n--- Step {step_num}/{len(workflow)}: {tool_name} ---")

        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            tool_choice={"type": "tool", "name": tool_name},
            messages=conversation
        )

        step_tokens = response.usage.input_tokens + response.usage.output_tokens
        total_tokens += step_tokens

        print(f"Stop Reason: {response.stop_reason}")
        print(f"Step Tokens: {step_tokens}")

        conversation.append({"role": "assistant", "content": response.content})

        for block in response.content:
            if block.type == "tool_use":
                print(f"✓ Executed: {block.name}")
                tool_result = execute_weather_tool(block.name, block.input)
                results[block.name] = tool_result

                conversation.append({
                    "role": "user",
                    "content": [{
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": tool_result
                    }]
                })

    print(f"\n--- Workflow Complete ---")
    print(f"Total Steps: {len(workflow)}")
    print(f"Total Tokens: {total_tokens}")
    print(f"Data Collected: {list(results.keys())}")

    # Get final synthesis
    final_response = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        messages=conversation + [{
            "role": "user",
            "content": "Synthesize all this data into a complete report"
        }]
    )

    print(f"\nFinal synthesis tokens: {final_response.usage.input_tokens + final_response.usage.output_tokens}")
    print(
        f"Grand total tokens: {total_tokens + final_response.usage.input_tokens + final_response.usage.output_tokens}")

    # Test Case 4: Error handling with wrong tool forced
    print("\n" + "=" * 80)
    print("TEST CASE 4: Forcing contextually inappropriate tool")
    print("=" * 80)

    inappropriate_query = "What's the capital of France?"

    print(f"\nQuery: {inappropriate_query}")
    print("Forcing: get_weather (inappropriate for this query)")

    response_inappropriate = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        tool_choice={"type": "tool", "name": "get_weather"},
        messages=[{"role": "user", "content": inappropriate_query}]
    )

    print(f"Stop Reason: {response_inappropriate.stop_reason}")
    print(f"Tokens: {response_inappropriate.usage.input_tokens + response_inappropriate.usage.output_tokens}")

    for block in response_inappropriate.content:
        if block.type == "tool_use":
            print(f"\nForced tool: {block.name}")
            print(f"Input: {block.input}")
            print("⚠️  Note: Claude had to use weather tool for non-weather query")
            print(f"   Location extracted: {block.input.get('location', 'N/A')}")

    # Test Case 5: Cost analysis of forced vs auto with multiple app_tools
    print("\n" + "=" * 80)
    print("TEST CASE 5: Token cost analysis - forced vs auto")
    print("=" * 80)

    test_queries = [
        "Current weather in Boston",
        "Forecast for Miami",
        "Air quality in Los Angeles"
    ]

    print(f"\nNumber of app_tools available: {len(tools)}")
    print("All tool definitions sent with each request\n")

    for query in test_queries:
        print(f"--- Query: {query} ---")

        # Auto
        resp_auto = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            tool_choice={"type": "auto"},
            messages=[{"role": "user", "content": query}]
        )

        auto_tool = None
        for block in resp_auto.content:
            if block.type == "tool_use":
                auto_tool = block.name

        # Forced (use the same tool auto chose)
        if auto_tool:
            resp_forced = client.messages.create(
                model=model,
                max_tokens=max_tokens,
                tools=tools,
                tool_choice={"type": "tool", "name": auto_tool},
                messages=[{"role": "user", "content": query}]
            )

            auto_tokens = resp_auto.usage.input_tokens + resp_auto.usage.output_tokens
            forced_tokens = resp_forced.usage.input_tokens + resp_forced.usage.output_tokens

            print(f"Auto tokens: {auto_tokens} (chose {auto_tool})")
            print(f"Forced tokens: {forced_tokens} (forced {auto_tool})")
            print(f"Difference: {abs(auto_tokens - forced_tokens)}")

        print()

    print("\n" + "=" * 80)
    print("KEY INSIGHTS:")
    print("- Forced specific tool provides deterministic behavior in multi-tool scenarios")
    print("- 'any' lets Claude choose but guarantees tool use")
    print("- Forced app_tools enable predictable workflows regardless of context")
    print("- All tool definitions consume input tokens even when unused")
    print("- Forced inappropriate app_tools still execute (Claude adapts)")
    print("- Best for: testing, orchestration, required execution sequences")
    print("=" * 80)


if __name__ == "__main__":
    run_multiple_tools_forced_example()