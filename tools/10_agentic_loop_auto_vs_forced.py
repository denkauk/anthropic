"""
Agentic Loop: Auto vs Forced

Advanced comparison of agentic behavior patterns:
- Autonomous tool selection (auto)
- Orchestrated tool execution (forced)
- Hybrid approaches
- Performance and cost trade-offs

Use case:
- AI agents
- Complex automation
- Decision-making systems
"""

import os
from dotenv import load_dotenv
import anthropic
import time
from app_tools.weather_tools import (
    get_all_weather_tools,
    execute_weather_tool
)

load_dotenv()


def run_agentic_loop_comparison():
    """
    Compares autonomous vs orchestrated agentic patterns.
    """
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    model = "claude-haiku-4-5"
    max_tokens = 2048
    tools = get_all_weather_tools()

    # Complex multi-city analysis task
    task = """
    Analyze weather conditions for a cross-country trip from New York to Los Angeles,
    stopping in Chicago and Denver. For each city:
    1. Get current weather
    2. Check air quality
    3. Get 3-day forecast

    Provide a comprehensive travel advisory.
    """

    cities = ["New York", "Chicago", "Denver", "Los Angeles"]

    print("=" * 80)
    print("AGENTIC PATTERN COMPARISON")
    print("=" * 80)
    print(f"\nTask: Multi-city weather analysis")
    print(f"Cities: {', '.join(cities)}")
    print(f"Required data per city: current weather, air quality, forecast")
    print(f"Total expected tool calls: {len(cities) * 3} = {len(cities)} cities × 3 app_tools")

    # Approach 1: Autonomous (auto)
    print("\n" + "=" * 80)
    print("APPROACH 1: AUTONOMOUS AGENT (tool_choice: auto)")
    print("=" * 80)
    print("Claude decides which app_tools to call and when")

    start_time_auto = time.time()

    messages_auto = [{"role": "user", "content": task}]

    auto_iterations = 0
    auto_tool_calls = []
    auto_total_input = 0
    auto_total_output = 0
    max_iterations = 20

    print("\nExecution trace:")

    for iteration in range(max_iterations):
        auto_iterations = iteration + 1

        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            tool_choice={"type": "auto"},
            messages=messages_auto
        )

        auto_total_input += response.usage.input_tokens
        auto_total_output += response.usage.output_tokens

        print(f"\n  Iteration {iteration + 1}:")
        print(f"    Stop: {response.stop_reason}")
        print(f"    Tokens: {response.usage.input_tokens + response.usage.output_tokens}")

        if response.stop_reason == "tool_use":
            messages_auto.append({"role": "assistant", "content": response.content})

            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    auto_tool_calls.append({
                        "tool": block.name,
                        "location": block.input.get("location", "N/A")
                    })
                    print(f"    Tool: {block.name} ({block.input.get('location', 'N/A')})")

                    result = execute_weather_tool(block.name, block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result
                    })

            messages_auto.append({"role": "user", "content": tool_results})

        elif response.stop_reason == "end_turn":
            print("\n  ✓ Agent completed task")

            for block in response.content:
                if hasattr(block, "text"):
                    final_response_auto = block.text
            break

    auto_duration = time.time() - start_time_auto
    auto_total_tokens = auto_total_input + auto_total_output

    print(f"\n--- Autonomous Agent Results ---")
    print(f"Iterations: {auto_iterations}")
    print(f"Tool calls: {len(auto_tool_calls)}")
    print(f"Total tokens: {auto_total_tokens:,}")
    print(f"Duration: {auto_duration:.2f}s")

    # Analyze tool call distribution
    tool_usage = {}
    city_coverage = {city: [] for city in cities}

    for call in auto_tool_calls:
        tool_name = call['tool']
        location = call['location']

        tool_usage[tool_name] = tool_usage.get(tool_name, 0) + 1

        for city in cities:
            if city.lower() in location.lower():
                city_coverage[city].append(tool_name)

    print(f"\nTool usage distribution:")
    for tool_name, count in tool_usage.items():
        print(f"  {tool_name}: {count}")

    print(f"\nCity coverage:")
    for city, tools_used in city_coverage.items():
        print(f"  {city}: {len(tools_used)} app_tools - {tools_used}")

    # Approach 2: Orchestrated (forced)
    print("\n" + "=" * 80)
    print("APPROACH 2: ORCHESTRATED EXECUTION (tool_choice: forced)")
    print("=" * 80)
    print("Pre-planned tool execution sequence")

    start_time_forced = time.time()

    messages_forced = [{"role": "user", "content": task}]

    # Pre-defined execution plan
    execution_plan = []
    for city in cities:
        execution_plan.append(("get_weather", city))
        execution_plan.append(("get_air_quality", city))
        execution_plan.append(("get_forecast", city))

    forced_total_input = 0
    forced_total_output = 0

    print(f"\nExecution plan: {len(execution_plan)} steps")
    print("\nExecution trace:")

    for step, (tool_name, city) in enumerate(execution_plan, 1):
        print(f"\n  Step {step}/{len(execution_plan)}: {tool_name} for {city}")

        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            tool_choice={"type": "tool", "name": tool_name},
            messages=messages_forced
        )

        forced_total_input += response.usage.input_tokens
        forced_total_output += response.usage.output_tokens

        print(f"    Tokens: {response.usage.input_tokens + response.usage.output_tokens}")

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

    # Get final synthesis
    print("\n  Synthesizing results...")
    final_synth = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=tools,
        messages=messages_forced + [{
            "role": "user",
            "content": "Provide comprehensive travel advisory based on all data"
        }]
    )

    forced_total_input += final_synth.usage.input_tokens
    forced_total_output += final_synth.usage.output_tokens

    for block in final_synth.content:
        if hasattr(block, "text"):
            final_response_forced = block.text

    forced_duration = time.time() - start_time_forced
    forced_total_tokens = forced_total_input + forced_total_output

    print(f"\n--- Orchestrated Execution Results ---")
    print(f"Planned steps: {len(execution_plan)}")
    print(f"Tool calls: {len(execution_plan)}")
    print(f"Total tokens: {forced_total_tokens:,}")
    print(f"Duration: {forced_duration:.2f}s")

    # Approach 3: Hybrid (guided auto)
    print("\n" + "=" * 80)
    print("APPROACH 3: HYBRID APPROACH (guided auto)")
    print("=" * 80)
    print("Auto mode with explicit guidance")

    start_time_hybrid = time.time()

    guided_task = f"""
    {task}

    Please systematically gather data for each city in order: {', '.join(cities)}.
    For each city, collect: current weather, air quality, and forecast.
    """

    messages_hybrid = [{"role": "user", "content": guided_task}]

    hybrid_iterations = 0
    hybrid_tool_calls = []
    hybrid_total_input = 0
    hybrid_total_output = 0

    print("\nExecution trace:")

    for iteration in range(max_iterations):
        hybrid_iterations = iteration + 1

        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=tools,
            tool_choice={"type": "auto"},
            messages=messages_hybrid
        )

        hybrid_total_input += response.usage.input_tokens
        hybrid_total_output += response.usage.output_tokens

        print(f"\n  Iteration {iteration + 1}: {response.stop_reason}")

        if response.stop_reason == "tool_use":
            messages_hybrid.append({"role": "assistant", "content": response.content})

            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    hybrid_tool_calls.append(block.name)
                    print(f"    Tool: {block.name}")

                    result = execute_weather_tool(block.name, block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result
                    })

            messages_hybrid.append({"role": "user", "content": tool_results})

        elif response.stop_reason == "end_turn":
            print("\n  ✓ Task completed")
            break

    hybrid_duration = time.time() - start_time_hybrid
    hybrid_total_tokens = hybrid_total_input + hybrid_total_output

    print(f"\n--- Hybrid Approach Results ---")
    print(f"Iterations: {hybrid_iterations}")
    print(f"Tool calls: {len(hybrid_tool_calls)}")
    print(f"Total tokens: {hybrid_total_tokens:,}")
    print(f"Duration: {hybrid_duration:.2f}s")

    # Comprehensive comparison
    print("\n" + "=" * 80)
    print("COMPREHENSIVE COMPARISON")
    print("=" * 80)

    approaches = [
        ("Autonomous (auto)", auto_iterations, len(auto_tool_calls), auto_total_tokens, auto_duration),
        ("Orchestrated (forced)", len(execution_plan), len(execution_plan), forced_total_tokens, forced_duration),
        ("Hybrid (guided auto)", hybrid_iterations, len(hybrid_tool_calls), hybrid_total_tokens, hybrid_duration)
    ]

    print(f"\n{'Approach':<25} {'Iterations':<12} {'Tool Calls':<12} {'Tokens':<12} {'Duration':<10}")
    print("-" * 80)

    for name, iterations, calls, tokens, duration in approaches:
        iter_str = str(iterations) if name != "Orchestrated (forced)" else "N/A"
        print(f"{name:<25} {iter_str:<12} {calls:<12} {tokens:<12,} {duration:<10.2f}s")

    # Efficiency metrics
    print("\n" + "=" * 80)
    print("EFFICIENCY METRICS")
    print("=" * 80)

    expected_calls = len(cities) * 3

    for name, iterations, calls, tokens, duration in approaches:
        completeness = (min(calls, expected_calls) / expected_calls) * 100
        tokens_per_call = tokens / calls if calls > 0 else 0

        print(f"\n{name}:")
        print(f"  Completeness: {completeness:.1f}% ({calls}/{expected_calls} calls)")
        print(f"  Avg tokens/call: {tokens_per_call:,.0f}")
        print(f"  Avg time/call: {duration / calls:.3f}s" if calls > 0 else "  N/A")

    # Recommendations
    print("\n" + "=" * 80)
    print("RECOMMENDATIONS")
    print("=" * 80)

    print("""
    AUTONOMOUS (auto):
      ✓ Best for: Flexible, intelligent task execution
      ✓ Advantages: Adaptive, context-aware, efficient
      ✗ Challenges: Less predictable, harder to debug
      💡 Use when: Task complexity varies, optimization needed

    ORCHESTRATED (forced):
      ✓ Best for: Deterministic workflows, compliance requirements
      ✓ Advantages: Predictable, debuggable, guaranteed execution
      ✗ Challenges: Inflexible, potentially inefficient
      💡 Use when: Exact sequence required, testing, auditing

    HYBRID (guided auto):
      ✓ Best for: Balance between control and flexibility
      ✓ Advantages: Guided but adaptive, good middle ground
      ✗ Challenges: Requires prompt engineering expertise
      💡 Use when: Some structure needed, optimization desired
    """)

    print("=" * 80)
    print("KEY INSIGHTS:")
    print("- Auto mode enables true agentic behavior")
    print("- Forced mode provides deterministic execution")
    print("- Hybrid approaches offer best of both worlds")
    print("- Token costs vary significantly by approach")
    print("- Completeness vs efficiency trade-offs")
    print("- Choose based on: predictability needs, cost constraints, task complexity")
    print("=" * 80)


if __name__ == "__main__":
    run_agentic_loop_comparison()