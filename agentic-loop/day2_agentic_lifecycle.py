"""
Day 2: Agentic Loop Lifecycle - Deep Dive into stop_reason Logic

This module demonstrates the complete lifecycle of an agentic loop with explicit
stop_reason evaluation, state transitions, and proper branching logic.

Key Learning Objectives:
1. Understand all stop_reason values and their meanings
2. Implement proper branching logic for each stop_reason
3. Track state transitions throughout the conversation
4. Recognize loop termination conditions

Critical for Exam: stop_reason evaluation is the PRIMARY mechanism for
controlling agentic loops. Natural language parsing is an anti-pattern.
"""

import os
import json
from typing import List, Dict, Any, Optional, Literal
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime

# CRITICAL: Load environment variables FIRST
from dotenv import load_dotenv

load_dotenv()

from anthropic import Anthropic
from anthropic.types import Message, ContentBlock, TextBlock, ToolUseBlock

# ============================================================================
# CONSTANTS & CONFIGURATION
# ============================================================================

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
MODEL_NAME = os.getenv("ANTHROPIC_MODEL", "claude-haiku-4-5")
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "4096"))

# Safety limit - NOT primary termination condition
MAX_ITERATIONS = 15


# ============================================================================
# TYPE DEFINITIONS
# ============================================================================

class StopReasonType(Enum):
    """
    All possible stop_reason values from Claude API.

    Exam Note: You must know ALL of these and their implications.
    """
    END_TURN = "end_turn"  # Model has completed its response
    TOOL_USE = "tool_use"  # Model wants to use one or more tools
    MAX_TOKENS = "max_tokens"  # Response hit token limit
    STOP_SEQUENCE = "stop_sequence"  # Hit custom stop sequence
    UNKNOWN = "unknown"  # Unexpected value (defensive programming)


class AgentState(Enum):
    """
    Agent lifecycle states for tracking loop progression.

    Exam Note: Explicit state management is a best practice.
    """
    INITIALIZED = "initialized"
    PROCESSING = "processing"
    AWAITING_TOOL_EXECUTION = "awaiting_tool_execution"
    TOOL_RESULTS_READY = "tool_results_ready"
    COMPLETED = "completed"
    ERROR = "error"
    MAX_ITERATIONS_REACHED = "max_iterations_reached"


@dataclass
class StateTransition:
    """Record of state changes for debugging and analysis."""
    from_state: AgentState
    to_state: AgentState
    stop_reason: Optional[str]
    timestamp: datetime
    iteration: int
    message: str


@dataclass
class AgentLoopContext:
    """
    Complete context for an agentic loop execution.

    Exam Note: This demonstrates proper state management pattern.
    """
    messages: List[Dict[str, Any]] = field(default_factory=list)
    current_state: AgentState = AgentState.INITIALIZED
    iterations: int = 0
    transitions: List[StateTransition] = field(default_factory=list)
    total_tokens_used: int = 0
    tool_calls_made: int = 0

    def add_transition(self, new_state: AgentState, stop_reason: Optional[str], message: str):
        """Record a state transition."""
        transition = StateTransition(
            from_state=self.current_state,
            to_state=new_state,
            stop_reason=stop_reason,
            timestamp=datetime.now(),
            iteration=self.iterations,
            message=message
        )
        self.transitions.append(transition)
        self.current_state = new_state

    def print_transition_log(self):
        """Display all state transitions for learning purposes."""
        print("\n" + "=" * 80)
        print("AGENTIC LOOP STATE TRANSITION LOG")
        print("=" * 80)
        for i, t in enumerate(self.transitions, 1):
            print(f"\n[Transition {i}] Iteration {t.iteration}")
            print(f"  {t.from_state.value} → {t.to_state.value}")
            print(f"  Stop Reason: {t.stop_reason or 'N/A'}")
            print(f"  Timestamp: {t.timestamp.strftime('%H:%M:%S.%f')[:-3]}")
            print(f"  Message: {t.message}")


# ============================================================================
# MOCK TOOL DEFINITIONS
# ============================================================================

def get_current_weather(location: str, unit: str = "fahrenheit") -> Dict[str, Any]:
    """
    Mock weather tool for demonstration.

    Exam Note: Tools should return structured data, not natural language.
    """
    # Simulate tool execution
    mock_data = {
        "location": location,
        "temperature": 72,
        "unit": unit,
        "conditions": "sunny",
        "humidity": 45,
        "wind_speed": 8
    }
    return mock_data


def search_database(query: str) -> Dict[str, Any]:
    """Mock database search tool."""
    return {
        "query": query,
        "results_found": 3,
        "results": [
            {"id": 1, "title": "Result 1", "relevance": 0.95},
            {"id": 2, "title": "Result 2", "relevance": 0.87},
            {"id": 3, "title": "Result 3", "relevance": 0.72}
        ]
    }


TOOL_DEFINITIONS = [
    {
        "name": "get_current_weather",
        "description": "Get the current weather in a given location. Returns temperature, conditions, humidity, and wind speed.",
        "input_schema": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "The city and state, e.g. San Francisco, CA"
                },
                "unit": {
                    "type": "string",
                    "enum": ["celsius", "fahrenheit"],
                    "description": "The unit of temperature to return"
                }
            },
            "required": ["location"]
        }
    },
    {
        "name": "search_database",
        "description": "Search the knowledge database for relevant information. Returns a list of matching results.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query"
                }
            },
            "required": ["query"]
        }
    }
]


# ============================================================================
# TOOL EXECUTION ROUTER
# ============================================================================

def execute_tool(tool_name: str, tool_input: Dict[str, Any]) -> Dict[str, Any]:
    """
    Execute a tool and return its result.

    Exam Note: Tool execution is deterministic and separate from model inference.
    """
    print(f"\n  🔧 Executing tool: {tool_name}")
    print(f"  📥 Input: {json.dumps(tool_input, indent=2)}")

    if tool_name == "get_current_weather":
        result = get_current_weather(**tool_input)
    elif tool_name == "search_database":
        result = search_database(**tool_input)
    else:
        result = {"error": f"Unknown tool: {tool_name}"}

    print(f"  📤 Output: {json.dumps(result, indent=2)}")
    return result


# ============================================================================
# CORE AGENTIC LOOP WITH EXPLICIT STOP_REASON LOGIC
# ============================================================================

def run_agentic_loop_with_lifecycle_demo(user_query: str) -> AgentLoopContext:
    """
    Complete agentic loop demonstrating all stop_reason branches and state transitions.

    THIS IS THE KEY FUNCTION FOR EXAM UNDERSTANDING.

    Architecture:
    1. Initialize context and client
    2. Start loop with stop_reason evaluation as PRIMARY control
    3. Branch explicitly on EACH possible stop_reason value
    4. Track state transitions throughout
    5. Terminate naturally when stop_reason == "end_turn"

    Exam Critical Points:
    - stop_reason is checked FIRST in loop condition
    - Each stop_reason has explicit handling
    - Iteration limit is SAFETY, not primary control
    - State is tracked explicitly
    - Natural language is NEVER parsed for control flow
    """

    if not ANTHROPIC_API_KEY:
        raise ValueError("ANTHROPIC_API_KEY not found in environment variables")

    client = Anthropic(api_key=ANTHROPIC_API_KEY)
    context = AgentLoopContext()

    # Initialize conversation with user query
    context.messages.append({
        "role": "user",
        "content": user_query
    })

    context.add_transition(
        AgentState.PROCESSING,
        None,
        f"Starting agentic loop for query: '{user_query}'"
    )

    print("\n" + "=" * 80)
    print("🤖 AGENTIC LOOP LIFECYCLE DEMONSTRATION")
    print("=" * 80)
    print(f"\n📝 User Query: {user_query}\n")

    # ========================================================================
    # MAIN AGENTIC LOOP
    #
    # Exam Note: The loop condition checks for tool_use explicitly.
    # This is the CORRECT pattern.
    # ========================================================================

    current_stop_reason: Optional[str] = None

    while context.iterations < MAX_ITERATIONS:
        context.iterations += 1

        print(f"\n{'─' * 80}")
        print(f"🔄 ITERATION {context.iterations}")
        print(f"{'─' * 80}")
        print(f"Current State: {context.current_state.value}")

        # ====================================================================
        # CALL CLAUDE API
        # ====================================================================

        try:
            print("\n📞 Calling Claude API...")
            response: Message = client.messages.create(
                model=MODEL_NAME,
                max_tokens=MAX_TOKENS,
                messages=context.messages,
                tools=TOOL_DEFINITIONS
            )

            context.total_tokens_used += response.usage.input_tokens + response.usage.output_tokens
            current_stop_reason = response.stop_reason

            print(f"✅ Received response")
            print(f"   Stop Reason: {current_stop_reason}")
            print(f"   Input Tokens: {response.usage.input_tokens}")
            print(f"   Output Tokens: {response.usage.output_tokens}")

        except Exception as e:
            context.add_transition(
                AgentState.ERROR,
                None,
                f"API call failed: {str(e)}"
            )
            print(f"\n❌ Error calling API: {e}")
            break

        # ====================================================================
        # CRITICAL SECTION: STOP_REASON EVALUATION
        #
        # Exam Critical: This is the PRIMARY mechanism for loop control.
        # Each stop_reason value requires different handling.
        # ====================================================================

        print(f"\n🎯 Evaluating stop_reason: '{current_stop_reason}'")

        # --------------------------------------------------------------------
        # BRANCH 1: tool_use - Model wants to use tools
        # --------------------------------------------------------------------
        if current_stop_reason == StopReasonType.TOOL_USE.value:
            print("   ↳ Branch: TOOL_USE - Model requested tool execution")

            context.add_transition(
                AgentState.AWAITING_TOOL_EXECUTION,
                current_stop_reason,
                "Model requested tool use - preparing to execute tools"
            )

            # Add assistant message with tool_use blocks
            assistant_message = {
                "role": "assistant",
                "content": response.content
            }
            context.messages.append(assistant_message)

            # Extract and execute ALL tool calls (can be multiple)
            tool_results = []
            tool_use_blocks = [block for block in response.content if block.type == "tool_use"]

            print(f"\n   Found {len(tool_use_blocks)} tool call(s)")

            for tool_use_block in tool_use_blocks:
                context.tool_calls_made += 1

                tool_name = tool_use_block.name
                tool_input = tool_use_block.input
                tool_use_id = tool_use_block.id

                # Execute the tool
                tool_result_content = execute_tool(tool_name, tool_input)

                # Format tool result for Claude
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tool_use_id,
                    "content": json.dumps(tool_result_content)
                })

            # Add tool results to conversation
            context.messages.append({
                "role": "user",
                "content": tool_results
            })

            context.add_transition(
                AgentState.TOOL_RESULTS_READY,
                None,
                f"Executed {len(tool_results)} tool(s) - continuing loop"
            )

            # Continue loop - this is KEY: we don't terminate on tool_use
            continue

        # --------------------------------------------------------------------
        # BRANCH 2: end_turn - Model has completed its response
        # --------------------------------------------------------------------
        elif current_stop_reason == StopReasonType.END_TURN.value:
            print("   ↳ Branch: END_TURN - Model completed response naturally")

            # Add final assistant message
            assistant_message = {
                "role": "assistant",
                "content": response.content
            }
            context.messages.append(assistant_message)

            context.add_transition(
                AgentState.COMPLETED,
                current_stop_reason,
                "Agent completed task successfully"
            )

            # Extract text response
            text_content = ""
            for block in response.content:
                if isinstance(block, TextBlock):
                    text_content += block.text

            print(f"\n📄 Final Response:\n{text_content}")

            # TERMINATE LOOP - This is the natural exit condition
            break

        # --------------------------------------------------------------------
        # BRANCH 3: max_tokens - Response was truncated
        # --------------------------------------------------------------------
        elif current_stop_reason == StopReasonType.MAX_TOKENS.value:
            print("   ↳ Branch: MAX_TOKENS - Response hit token limit")

            context.add_transition(
                AgentState.ERROR,
                current_stop_reason,
                "Response truncated - max_tokens reached"
            )

            print("\n⚠️  Warning: Response was truncated due to max_tokens limit")
            print("   Consider increasing max_tokens or implementing continuation logic")

            # In production, you might continue with a follow-up prompt
            # For this demo, we'll terminate
            break

        # --------------------------------------------------------------------
        # BRANCH 4: stop_sequence - Custom stop sequence hit
        # --------------------------------------------------------------------
        elif current_stop_reason == StopReasonType.STOP_SEQUENCE.value:
            print("   ↳ Branch: STOP_SEQUENCE - Custom stop sequence encountered")

            context.add_transition(
                AgentState.COMPLETED,
                current_stop_reason,
                "Custom stop sequence triggered"
            )

            # Handle based on your stop_sequence configuration
            break

        # --------------------------------------------------------------------
        # BRANCH 5: Unknown/Unexpected stop_reason (defensive)
        # --------------------------------------------------------------------
        else:
            print(f"   ↳ Branch: UNKNOWN - Unexpected stop_reason: {current_stop_reason}")

            context.add_transition(
                AgentState.ERROR,
                current_stop_reason,
                f"Unexpected stop_reason encountered: {current_stop_reason}"
            )

            print(f"\n⚠️  Unexpected stop_reason: {current_stop_reason}")
            break

    # ========================================================================
    # POST-LOOP: Check if max iterations reached (safety limit)
    # ========================================================================

    if context.iterations >= MAX_ITERATIONS:
        print(f"\n⚠️  Max iterations ({MAX_ITERATIONS}) reached - safety limit triggered")
        context.add_transition(
            AgentState.MAX_ITERATIONS_REACHED,
            None,
            "Safety limit triggered - max iterations exceeded"
        )

    # ========================================================================
    # SUMMARY
    # ========================================================================

    print("\n" + "=" * 80)
    print("📊 EXECUTION SUMMARY")
    print("=" * 80)
    print(f"Final State: {context.current_state.value}")
    print(f"Total Iterations: {context.iterations}")
    print(f"Tool Calls Made: {context.tool_calls_made}")
    print(f"Total Tokens Used: {context.total_tokens_used}")
    print(f"State Transitions: {len(context.transitions)}")

    return context


# ============================================================================
# COMPARISON DEMO: CORRECT vs INCORRECT PATTERNS
# ============================================================================

def demonstrate_stop_reason_comparison():
    """
    Side-by-side comparison of correct vs incorrect loop control.

    Exam Note: This demonstrates the most common anti-pattern.
    """

    print("\n" + "=" * 80)
    print("🔍 COMPARISON: Correct vs Incorrect Loop Control")
    print("=" * 80)

    print("\n❌ INCORRECT PATTERN (Anti-pattern - DO NOT USE):")
    print("=" * 60)
    print("""
# BAD: Parsing natural language for termination
while iterations < max_iterations:
    response = client.messages.create(...)

    text = extract_text(response)

    # ❌ WRONG: Relying on natural language cues
    if "I'm done" in text or "task complete" in text:
        break

    # ❌ WRONG: Model might say these things conversationally
    # This is unreliable and not architectural
    """)

    print("\n✅ CORRECT PATTERN (Architectural - USE THIS):")
    print("=" * 60)
    print("""
# GOOD: Explicit stop_reason evaluation
while True:
    response = client.messages.create(...)

    # ✅ CORRECT: Check stop_reason explicitly
    if response.stop_reason == "end_turn":
        # Natural completion - terminate
        break
    elif response.stop_reason == "tool_use":
        # Execute tools and continue
        execute_tools(response)
        continue
    elif response.stop_reason == "max_tokens":
        # Handle truncation
        handle_max_tokens()
        break

    # Safety limit (not primary control)
    if iterations >= max_iterations:
        break
    """)

    print("\n📚 Key Differences:")
    print("─" * 60)
    print("1. stop_reason is STRUCTURAL (from API), not content-based")
    print("2. stop_reason is RELIABLE, NL parsing is unpredictable")
    print("3. stop_reason is ARCHITECTURAL best practice")
    print("4. Iteration limit is SAFETY NET, not primary control")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Run the Day 2 lifecycle demonstration."""

    print("\n" + "=" * 80)
    print("DAY 2: AGENTIC LOOP LIFECYCLE - STOP_REASON DEEP DIVE")
    print("=" * 80)

    # Demo 1: Full lifecycle with tool use
    print("\n\n🎯 DEMO 1: Complete Agentic Loop with Tool Use")
    print("=" * 80)

    context = run_agentic_loop_with_lifecycle_demo(
        "What's the weather in San Francisco, and then search for 'weather safety tips'?"
    )

    # Print detailed transition log
    context.print_transition_log()

    # Demo 2: Comparison of patterns
    print("\n\n")
    demonstrate_stop_reason_comparison()

    # Demo 3: Simple query without tools
    print("\n\n🎯 DEMO 2: Simple Query (end_turn without tool_use)")
    print("=" * 80)

    simple_context = run_agentic_loop_with_lifecycle_demo(
        "Explain what an agentic loop is in one sentence."
    )

    print("\n\n✅ Day 2 Demonstrations Complete!")
    print("\n📚 Key Takeaways:")
    print("   1. stop_reason is the PRIMARY loop control mechanism")
    print("   2. Each stop_reason requires explicit handling")
    print("   3. tool_use → continue loop, end_turn → terminate")
    print("   4. State tracking provides observability")
    print("   5. Iteration limits are safety nets, not primary control")


if __name__ == "__main__":
    main()