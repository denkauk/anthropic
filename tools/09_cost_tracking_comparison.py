"""
Cost Tracking and Comparison

Comprehensive cost analysis across tool_choice options:
- Token usage by tool_choice type
- Multi-turn conversation costs
- Tool definition overhead
- Cost optimization strategies

Use case:
- Budget planning
- Cost optimization
- Architecture decisions
"""

import os
from dotenv import load_dotenv
import anthropic
from typing import List, Dict, Any
from app_tools.weather_tools import (
    get_all_weather_tools,
    get_weather_tool_definition,
    execute_weather_tool
)

load_dotenv()


class CostTracker:
    """Tracks and analyzes API costs."""

    # Claude 3.5 Sonnet pricing (as of 2024)
    INPUT_TOKEN_PRICE = 3.00 / 1_000_000  # $3 per million tokens
    OUTPUT_TOKEN_PRICE = 15.00 / 1_000_000  # $15 per million tokens

    def __init__(self):
        self.sessions: List[Dict[str, Any]] = []

    def add_session(self, name: str, input_tokens: int, output_tokens: int, metadata: Dict = None):
        """Add a session with token usage."""
        cost = (
                input_tokens * self.INPUT_TOKEN_PRICE +
                output_tokens * self.OUTPUT_TOKEN_PRICE
        )

        self.sessions.append({
            "name": name,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": input_tokens + output_tokens,
            "cost": cost,
            "metadata": metadata or {}
        })

    def print_summary(self):
        """Print cost analysis summary."""
        if not self.sessions:
            print("No sessions tracked")
            return

        print("\n" + "=" * 80)
        print("COST ANALYSIS SUMMARY")
        print("=" * 80)

        for session in self.sessions:
            print(f"\n{session['name']}:")
            print(f"  Input tokens:  {session['input_tokens']:>8,}")
            print(f"  Output tokens: {session['output_tokens']:>8,}")
            print(f"  Total tokens:  {session['total_tokens']:>8,}")
            print(f"  Cost:          ${session['cost']:.6f}")

            if session['metadata']:
                for key, value in session['metadata'].items():
                    print(f"  {key}: {value}")

        total_cost = sum(s['cost'] for s in self.sessions)
        total_tokens = sum(s['total_tokens'] for s in self.sessions)

        print(f"\n{'=' * 80}")
        print(f"TOTAL COST: ${total_cost:.6f}")
        print(f"TOTAL TOKENS: {total_tokens:,}")
        print(f"{'=' * 80}\n")

    def compare_sessions(self, session_names: List[str]):
        """Compare specific sessions."""
        sessions = [s for s in self.sessions if s['name'] in session_names]

        if len(sessions) < 2:
            print("Need at least 2 sessions to compare")
            return

        print("\n" + "=" * 80)
        print("SESSION COMPARISON")
        print("=" * 80)

        baseline = sessions[0]
        print(f"\nBaseline: {baseline['name']}")

        for session in sessions[1:]:
            cost_diff = session['cost'] - baseline['cost']
            cost_diff_pct = (cost_diff / baseline['cost']) * 100 if baseline['cost'] > 0 else 0

            token_diff = session['total_tokens'] - baseline['total_tokens']
            token_diff_pct = (token_diff / baseline['total_tokens']) * 100 if baseline['total_tokens'] > 0 else 0

            print(f"\n{session['name']} vs {baseline['name']}:")
            print(f"  Cost difference:  ${cost_diff:+.6f} ({cost_diff_pct:+.1f}%)")
            print(f"  Token difference: {token_diff:+,} ({token_diff_pct:+.1f}%)")


def run_cost_tracking_comparison():
    """
    Comprehensive cost comparison across tool_choice options.
    """
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    model = "claude-haiku-4-5"
    max_tokens = 1024

    tracker = CostTracker()

    # Test Case 1: Single tool - different tool_choice options
    print("=" * 80)
    print("TEST CASE 1: Single tool - tool_choice comparison")
    print("=" * 80)

    query_1 = "What's the weather in Seattle?"
    single_tool = [get_weather_tool_definition()]

    # 1a. Auto
    print("\n--- tool_choice: auto ---")
    response_auto = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=single_tool,
        tool_choice={"type": "auto"},
        messages=[{"role": "user", "content": query_1}]
    )

    print(f"Stop Reason: {response_auto.stop_reason}")
    tracker.add_session(
        "Single Tool - Auto",
        response_auto.usage.input_tokens,
        response_auto.usage.output_tokens,
        {"stop_reason": response_auto.stop_reason, "query": query_1}
    )

    # 1b. Any
    print("\n--- tool_choice: any ---")
    response_any = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=single_tool,
        tool_choice={"type": "any"},
        messages=[{"role": "user", "content": query_1}]
    )

    print(f"Stop Reason: {response_any.stop_reason}")
    tracker.add_session(
        "Single Tool - Any",
        response_any.usage.input_tokens,
        response_any.usage.output_tokens,
        {"stop_reason": response_any.stop_reason, "query": query_1}
    )

    # 1c. Forced specific
    print("\n--- tool_choice: forced specific ---")
    response_forced = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=single_tool,
        tool_choice={"type": "tool", "name": "get_weather"},
        messages=[{"role": "user", "content": query_1}]
    )

    print(f"Stop Reason: {response_forced.stop_reason}")
    tracker.add_session(
        "Single Tool - Forced",
        response_forced.usage.input_tokens,
        response_forced.usage.output_tokens,
        {"stop_reason": response_forced.stop_reason, "query": query_1}
    )

    # 1d. No app_tools
    print("\n--- No app_tools ---")
    response_none = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": query_1}]
    )

    print(f"Stop Reason: {response_none.stop_reason}")
    tracker.add_session(
        "No Tools",
        response_none.usage.input_tokens,
        response_none.usage.output_tokens,
        {"stop_reason": response_none.stop_reason, "query": query_1}
    )

    tracker.compare_sessions([
        "Single Tool - Auto",
        "Single Tool - Any",
        "Single Tool - Forced",
        "No Tools"
    ])

    # Test Case 2: Multiple app_tools overhead
    print("\n" + "=" * 80)
    print("TEST CASE 2: Tool definition overhead (1 vs 3 app_tools)")
    print("=" * 80)

    query_2 = "Current weather in Portland"
    all_tools = get_all_weather_tools()

    # 2a. Single tool
    print("\n--- 1 tool available ---")
    response_1tool = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=single_tool,
        tool_choice={"type": "auto"},
        messages=[{"role": "user", "content": query_2}]
    )

    tracker.add_session(
        "1 Tool Available",
        response_1tool.usage.input_tokens,
        response_1tool.usage.output_tokens,
        {"num_tools": 1}
    )

    # 2b. Three app_tools
    print("\n--- 3 app_tools available ---")
    response_3tools = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=all_tools,
        tool_choice={"type": "auto"},
        messages=[{"role": "user", "content": query_2}]
    )

    tracker.add_session(
        "3 Tools Available",
        response_3tools.usage.input_tokens,
        response_3tools.usage.output_tokens,
        {"num_tools": 3}
    )

    overhead_tokens = response_3tools.usage.input_tokens - response_1tool.usage.input_tokens
    print(f"\nTool definition overhead: {overhead_tokens} input tokens")
    print(f"Per additional tool: ~{overhead_tokens / 2} tokens")

    # Test Case 3: Multi-turn conversation costs
    print("\n" + "=" * 80)
    print("TEST CASE 3: Multi-turn conversation with app_tools")
    print("=" * 80)

    conversation_turns = [
        "What's the weather in Denver?",
        "How about tomorrow?",
        "Is the air quality good?"
    ]

    messages = []
    total_input = 0
    total_output = 0

    print("\nExecuting multi-turn conversation:\n")

    for turn, user_msg in enumerate(conversation_turns, 1):
        messages.append({"role": "user", "content": user_msg})

        print(f"Turn {turn}: {user_msg}")

        # Get response
        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=all_tools,
            tool_choice={"type": "auto"},
            messages=messages
        )

        turn_input = response.usage.input_tokens
        turn_output = response.usage.output_tokens
        total_input += turn_input
        total_output += turn_output

        print(f"  Input: {turn_input}, Output: {turn_output}")

        # Handle tool use
        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})

            for block in response.content:
                if block.type == "tool_use":
                    result = execute_weather_tool(block.name, block.input)
                    messages.append({
                        "role": "user",
                        "content": [{
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": result
                        }]
                    })

            # Get final response
            final_resp = client.messages.create(
                model=model,
                max_tokens=max_tokens,
                tools=all_tools,
                messages=messages
            )

            total_input += final_resp.usage.input_tokens
            total_output += final_resp.usage.output_tokens

            messages.append({"role": "assistant", "content": final_resp.content})
        else:
            messages.append({"role": "assistant", "content": response.content})

    tracker.add_session(
        "Multi-turn Conversation",
        total_input,
        total_output,
        {"turns": len(conversation_turns)}
    )

    print(f"\nConversation total: {total_input + total_output:,} tokens")
    print(f"Average per turn: {(total_input + total_output) // len(conversation_turns):,} tokens")

    # Test Case 4: Complete workflow cost
    print("\n" + "=" * 80)
    print("TEST CASE 4: Complete workflow - forced sequence")
    print("=" * 80)

    location = "Austin"
    workflow_tools = ["get_weather", "get_air_quality", "get_forecast"]

    workflow_messages = [{"role": "user", "content": f"Complete analysis for {location}"}]
    workflow_input = 0
    workflow_output = 0

    print(f"\nExecuting workflow: {' -> '.join(workflow_tools)}\n")

    for step, tool_name in enumerate(workflow_tools, 1):
        print(f"Step {step}: {tool_name}")

        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            tools=all_tools,
            tool_choice={"type": "tool", "name": tool_name},
            messages=workflow_messages
        )

        workflow_input += response.usage.input_tokens
        workflow_output += response.usage.output_tokens

        print(f"  Tokens: {response.usage.input_tokens + response.usage.output_tokens}")

        workflow_messages.append({"role": "assistant", "content": response.content})

        for block in response.content:
            if block.type == "tool_use":
                result = execute_weather_tool(block.name, block.input)
                workflow_messages.append({
                    "role": "user",
                    "content": [{
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result
                    }]
                })

    tracker.add_session(
        "Forced Workflow",
        workflow_input,
        workflow_output,
        {"steps": len(workflow_tools)}
    )

    # Test Case 5: Cost optimization strategies
    print("\n" + "=" * 80)
    print("TEST CASE 5: Cost optimization strategies")
    print("=" * 80)

    optimization_query = "General weather information"

    # Strategy 1: Tools disabled
    print("\n--- Strategy 1: Disable app_tools (not needed) ---")
    resp_opt1 = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": optimization_query}]
    )

    tracker.add_session(
        "Optimization: No Tools",
        resp_opt1.usage.input_tokens,
        resp_opt1.usage.output_tokens,
        {"strategy": "disable_tools"}
    )

    # Strategy 2: Minimal tool set
    print("\n--- Strategy 2: Minimal tool set (1 tool) ---")
    resp_opt2 = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=single_tool,
        tool_choice={"type": "auto"},
        messages=[{"role": "user", "content": optimization_query}]
    )

    tracker.add_session(
        "Optimization: Minimal Tools",
        resp_opt2.usage.input_tokens,
        resp_opt2.usage.output_tokens,
        {"strategy": "minimal_toolset"}
    )

    # Strategy 3: Full tool set
    print("\n--- Strategy 3: Full tool set (3 app_tools) ---")
    resp_opt3 = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        tools=all_tools,
        tool_choice={"type": "auto"},
        messages=[{"role": "user", "content": optimization_query}]
    )

    tracker.add_session(
        "Optimization: Full Toolset",
        resp_opt3.usage.input_tokens,
        resp_opt3.usage.output_tokens,
        {"strategy": "full_toolset"}
    )

    tracker.compare_sessions([
        "Optimization: No Tools",
        "Optimization: Minimal Tools",
        "Optimization: Full Toolset"
    ])

    # Print final summary
    tracker.print_summary()

    # Cost projections
    print("\n" + "=" * 80)
    print("COST PROJECTIONS")
    print("=" * 80)

    requests_per_day = [100, 1000, 10000, 100000]

    for session in tracker.sessions[:4]:  # First 4 sessions
        print(f"\n{session['name']}:")
        print(f"  Cost per request: ${session['cost']:.6f}")

        for req_count in requests_per_day:
            daily_cost = session['cost'] * req_count
            monthly_cost = daily_cost * 30

            print(f"  {req_count:>6,} req/day: ${daily_cost:>8.2f}/day, ${monthly_cost:>10.2f}/month")

    print("\n" + "=" * 80)
    print("KEY INSIGHTS:")
    print("- Tool definitions add to input token count")
    print("- More app_tools = higher cost per request (even if unused)")
    print("- Multi-turn conversations accumulate context costs")
    print("- 'auto' often most cost-effective (smart tool selection)")
    print("- Disable app_tools when not needed for significant savings")
    print("- Monitor stop_reason for billing optimization")
    print("- Consider tool count vs. capability trade-offs")
    print("=" * 80)


if __name__ == "__main__":
    run_cost_tracking_comparison()