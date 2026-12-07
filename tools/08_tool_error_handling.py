"""
Tool Error Handling

Demonstrates robust error handling for tool execution:
- Tool execution failures
- Invalid tool inputs
- Network/timeout simulation
- Graceful degradation
- Retry logic

Use case:
- Production resilience
- User experience maintenance
- Error recovery strategies
"""

import os
from dotenv import load_dotenv
import anthropic
import json
from app_tools.weather_tools import get_all_weather_tools

load_dotenv()


def execute_tool_with_errors(tool_name: str, tool_input: dict, simulate_error: str = None) -> str:
    """
    Mock tool execution with error simulation.

    Args:
        tool_name: Name of tool to execute
        tool_input: Tool input parameters
        simulate_error: Type of error to simulate ('invalid_input', 'timeout', 'not_found', None)
    """
    if simulate_error == "invalid_input":
        return json.dumps({
            "error": "InvalidInput",
            "message": "Location parameter is malformed",
            "code": 400
        })

    elif simulate_error == "timeout":
        return json.dumps({
            "error": "Timeout",
            "message": "Request timed out after 30 seconds",
            "code": 504
        })

    elif simulate_error == "not_found":
        return json.dumps({
            "error": "NotFound",
            "message": f"Location '{tool_input.get('location')}' not found in database",
            "code": 404
        })

    elif simulate_error == "service_unavailable":
        return json.dumps({
            "error": "ServiceUnavailable",
            "message": "Weather service is currently unavailable",
            "code": 503
        })

    # Success case
    if tool_name == "get_weather":
        return json.dumps({
            "location": tool_input.get("location"),
            "temperature": 68,
            "conditions": "Sunny",
            "humidity": 45
        })
    elif tool_name == "get_forecast":
        return json.dumps({
            "location": tool_input.get("location"),
            "forecast": [
                {"day": 1, "high": 72, "low": 55},
                {"day": 2, "high": 70, "low": 53}
            ]
        })
    else:
        return json.dumps({"data": "success"})


def run_tool_error_handling_example():
    """
    Demonstrates error handling patterns for tool execution.
    """
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    model = "claude-haiku-4-5"
    max_tokens = 1024
    tools = get_all_weather_tools()

    # Test Case 1: Invalid input error
    print("=" * 80)
    print("TEST CASE 1: Handling invalid input error")
    print("=" * 80)

    user_query_1 = "What's the weather in San Francisco?"

    messages_1 = [{"role": "user", "content": user_query_1}]

    response_1 = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        tool_choice={"type": "auto"},
        messages=messages_1
    )

    print(f"\nUser: {user_query_1}")
    print(f"Stop Reason: {response_1.stop_reason}")

    if response_1.stop_reason == "tool_use":
        messages_1.append({"role": "assistant", "content": response_1.content})

        for block in response_1.content:
            if block.type == "tool_use":
                print(f"\nTool called: {block.name}")

                # Simulate error
                error_result = execute_tool_with_errors(
                    block.name,
                    block.input,
                    simulate_error="invalid_input"
                )

                print(f"Error result: {error_result}")

                messages_1.append({
                    "role": "user",
                    "content": [{
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": error_result,
                        "is_error": True
                    }]
                })

        # Get Claude's response to error
        response_1b = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            messages=messages_1
        )

        print(f"\nClaude's response to error:")
        print(f"Stop Reason: {response_1b.stop_reason}")

        for block in response_1b.content:
            if hasattr(block, "text"):
                print(f"Response: {block.text}")

    # Test Case 2: Service unavailable with retry
    print("\n" + "=" * 80)
    print("TEST CASE 2: Service unavailable - retry logic")
    print("=" * 80)

    user_query_2 = "Check weather in Boston"

    max_retries = 3
    retry_count = 0
    success = False

    messages_2 = [{"role": "user", "content": user_query_2}]

    print(f"\nUser: {user_query_2}")
    print(f"Max retries: {max_retries}\n")

    while retry_count < max_retries and not success:
        retry_count += 1
        print(f"--- Attempt {retry_count}/{max_retries} ---")

        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            tool_choice={"type": "auto"},
            messages=messages_2
        )

        if response.stop_reason == "tool_use":
            messages_2.append({"role": "assistant", "content": response.content})

            for block in response.content:
                if block.type == "tool_use":
                    # Simulate failure on first 2 attempts, success on 3rd
                    if retry_count < 3:
                        result = execute_tool_with_errors(
                            block.name,
                            block.input,
                            simulate_error="service_unavailable"
                        )
                        print(f"Tool: {block.name} - FAILED")
                        print(f"Error: {result}")

                        messages_2.append({
                            "role": "user",
                            "content": [{
                                "type": "tool_result",
                                "tool_use_id": block.id,
                                "content": result,
                                "is_error": True
                            }]
                        })
                    else:
                        result = execute_tool_with_errors(block.name, block.input)
                        print(f"Tool: {block.name} - SUCCESS")
                        success = True

                        messages_2.append({
                            "role": "user",
                            "content": [{
                                "type": "tool_result",
                                "tool_use_id": block.id,
                                "content": result
                            }]
                        })

        if not success and retry_count < max_retries:
            print("Retrying...\n")

    if success:
        print(f"\n✓ Succeeded after {retry_count} attempt(s)")

        final_response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            messages=messages_2
        )

        for block in final_response.content:
            if hasattr(block, "text"):
                print(f"Final response: {block.text}")
    else:
        print(f"\n✗ Failed after {max_retries} retries")

    # Test Case 3: Graceful degradation
    print("\n" + "=" * 80)
    print("TEST CASE 3: Graceful degradation when app_tools fail")
    print("=" * 80)

    user_query_3 = "What's the weather like in Chicago and should I bring an umbrella?"

    messages_3 = [{"role": "user", "content": user_query_3}]

    print(f"\nUser: {user_query_3}")

    response_3 = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        tool_choice={"type": "auto"},
        messages=messages_3
    )

    if response_3.stop_reason == "tool_use":
        messages_3.append({"role": "assistant", "content": response_3.content})

        for block in response_3.content:
            if block.type == "tool_use":
                print(f"\nTool attempted: {block.name}")

                # Simulate complete failure
                error_result = execute_tool_with_errors(
                    block.name,
                    block.input,
                    simulate_error="timeout"
                )

                print(f"Result: TIMEOUT")

                messages_3.append({
                    "role": "user",
                    "content": [{
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": error_result,
                        "is_error": True
                    }]
                })

        # Get graceful degradation response
        response_3b = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            messages=messages_3
        )

        print(f"\n✓ Claude provides graceful degradation:")
        print(f"Stop Reason: {response_3b.stop_reason}")

        for block in response_3b.content:
            if hasattr(block, "text"):
                print(f"\nGraceful response:\n{block.text}")

    # Test Case 4: Multiple app_tools, partial failure
    print("\n" + "=" * 80)
    print("TEST CASE 4: Partial tool failure - some succeed, some fail")
    print("=" * 80)

    user_query_4 = "Get weather and air quality for Seattle"

    messages_4 = [{"role": "user", "content": user_query_4}]

    print(f"\nUser: {user_query_4}")

    # Track tool execution
    tool_results_map = {
        "get_weather": ("success", None),
        "get_air_quality": ("error", "service_unavailable"),
        "get_forecast": ("success", None)
    }

    iteration = 0
    max_iterations = 5

    while iteration < max_iterations:
        iteration += 1

        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            tool_choice={"type": "auto"},
            messages=messages_4
        )

        print(f"\n--- Iteration {iteration} ---")
        print(f"Stop Reason: {response.stop_reason}")

        if response.stop_reason == "tool_use":
            messages_4.append({"role": "assistant", "content": response.content})

            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    result_type, error_type = tool_results_map.get(
                        block.name,
                        ("success", None)
                    )

                    if result_type == "error":
                        result = execute_tool_with_errors(
                            block.name,
                            block.input,
                            simulate_error=error_type
                        )
                        print(f"  {block.name}: FAILED ({error_type})")

                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": result,
                            "is_error": True
                        })
                    else:
                        result = execute_tool_with_errors(block.name, block.input)
                        print(f"  {block.name}: SUCCESS")

                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": result
                        })

            messages_4.append({"role": "user", "content": tool_results})

        elif response.stop_reason == "end_turn":
            print("\n✓ Task completed with partial results")
            for block in response.content:
                if hasattr(block, "text"):
                    print(f"\nFinal response:\n{block.text}")
            break

    # Test Case 5: Error recovery strategies comparison
    print("\n" + "=" * 80)
    print("TEST CASE 5: Error recovery strategies comparison")
    print("=" * 80)

    strategies = [
        ("immediate_fail", "Fail immediately on error"),
        ("retry_once", "Retry once then fail"),
        ("fallback_tool", "Try alternative tool on failure"),
        ("graceful_degrade", "Continue with partial data")
    ]

    print("\nComparing error recovery approaches:\n")

    for strategy_name, description in strategies:
        print(f"--- Strategy: {strategy_name} ---")
        print(f"Description: {description}")

        query = "Weather in Miami"
        messages_strategy = [{"role": "user", "content": query}]

        response_strategy = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            tool_choice={"type": "auto"},
            messages=messages_strategy
        )

        if response_strategy.stop_reason == "tool_use":
            messages_strategy.append({"role": "assistant", "content": response_strategy.content})

            for block in response_strategy.content:
                if block.type == "tool_use":
                    if strategy_name == "immediate_fail":
                        result = execute_tool_with_errors(
                            block.name,
                            block.input,
                            simulate_error="timeout"
                        )
                        messages_strategy.append({
                            "role": "user",
                            "content": [{
                                "type": "tool_result",
                                "tool_use_id": block.id,
                                "content": result,
                                "is_error": True
                            }]
                        })
                    else:
                        # Other strategies get success
                        result = execute_tool_with_errors(block.name, block.input)
                        messages_strategy.append({
                            "role": "user",
                            "content": [{
                                "type": "tool_result",
                                "tool_use_id": block.id,
                                "content": result
                            }]
                        })

            final = client.messages.create(
                model=model,
                max_tokens=max_tokens,
                tools=tools,
                messages=messages_strategy
            )

            tokens = final.usage.input_tokens + final.usage.output_tokens
            print(f"Outcome: {final.stop_reason}")
            print(f"Tokens: {tokens}")
            print(f"Message final: {final.content[0].text}")

        print()

    print("\n" + "=" * 80)
    print("KEY INSIGHTS:")
    print("- Always handle tool errors gracefully")
    print("- Use 'is_error': True in tool_result for error responses")
    print("- Claude can intelligently respond to error messages")
    print("- Implement retry logic for transient failures")
    print("- Graceful degradation maintains user experience")
    print("- Track error types for monitoring and debugging")
    print("- Consider fallback app_tools or alternative approaches")
    print("- Partial success is better than complete failure")
    print("=" * 80)


if __name__ == "__main__":
    run_tool_error_handling_example()