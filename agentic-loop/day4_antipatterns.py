"""
Day 4: Anti-Patterns vs Best Practices

This module demonstrates common ANTI-PATTERNS in agentic loop implementation
alongside the CORRECT architectural patterns. Understanding what NOT to do
is critical for the certification exam.

Key Learning Objectives:
1. Identify common anti-patterns in agent implementations
2. Understand why these patterns fail
3. Learn the correct architectural alternatives
4. Recognize anti-patterns in exam scenarios

Exam Critical: The exam WILL test your ability to identify anti-patterns
and choose the correct architectural approach.
"""

import os
import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

# CRITICAL: Load environment variables FIRST
from dotenv import load_dotenv

load_dotenv()

from anthropic import Anthropic
from anthropic.types import Message

# ============================================================================
# CONFIGURATION
# ============================================================================

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
MODEL_NAME = os.getenv("ANTHROPIC_MODEL", "claude-haiku-4-5")
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "4096"))


# ============================================================================
# ANTI-PATTERN 1: Natural Language Parsing for Loop Control
# ============================================================================

def antipattern_1_natural_language_termination():
    """
    ❌ ANTI-PATTERN: Parsing natural language to determine loop termination.

    Why This Fails:
    - Model might use these phrases conversationally
    - Unreliable and unpredictable
    - Not architectural - relies on content, not structure
    - Can cause premature or late termination

    Exam Note: This is the #1 anti-pattern tested on the exam.
    """

    print("\n" + "=" * 80)
    print("❌ ANTI-PATTERN 1: Natural Language Parsing for Termination")
    print("=" * 80)

    if not ANTHROPIC_API_KEY:
        print("⚠️  API key not configured - showing code example only\n")
        print_antipattern_1_code()
        return

    client = Anthropic(api_key=ANTHROPIC_API_KEY)
    messages = [{"role": "user", "content": "Tell me about agentic loops and end with 'I'm done'."}]

    print("\n🔴 BAD IMPLEMENTATION:")
    print("─" * 80)

    iterations = 0
    max_iterations = 5

    # ❌ BAD: Looking for natural language cues
    completion_phrases = ["I'm done", "task complete", "finished", "all done"]

    while iterations < max_iterations:
        iterations += 1
        print(f"\nIteration {iterations}:")

        response = client.messages.create(
            model=MODEL_NAME,
            max_tokens=MAX_TOKENS,
            messages=messages
        )

        # Extract text
        text_content = ""
        for block in response.content:
            if hasattr(block, 'text'):
                text_content += block.text

        print(f"Response: {text_content[:100]}...")

        # ❌ BAD: Checking if response contains completion phrases
        should_terminate = any(phrase.lower() in text_content.lower() for phrase in completion_phrases)

        print(f"Checking for completion phrases: {should_terminate}")

        if should_terminate:
            print("❌ Terminating based on natural language detection")
            break

        # Add to messages (this is wrong anyway - no tool use)
        messages.append({"role": "assistant", "content": response.content})
        messages.append({"role": "user", "content": "Continue"})

    print("\n❌ PROBLEMS WITH THIS APPROACH:")
    print("   • Model might say 'I'm done' conversationally")
    print("   • Phrases are ambiguous and context-dependent")
    print("   • Not reliable or architectural")
    print("   • Disconnected from actual task completion")


def best_practice_1_stop_reason_termination():
    """
    ✅ BEST PRACTICE: Use stop_reason for loop control.

    Why This Works:
    - stop_reason is structural (from API response)
    - Reliable and predictable
    - Architectural best practice
    - Directly reflects model's state

    Exam Note: This is the CORRECT pattern you must choose on the exam.
    """

    print("\n" + "=" * 80)
    print("✅ BEST PRACTICE 1: stop_reason Based Termination")
    print("=" * 80)

    if not ANTHROPIC_API_KEY:
        print("⚠️  API key not configured - showing code example only\n")
        print_best_practice_1_code()
        return

    client = Anthropic(api_key=ANTHROPIC_API_KEY)
    messages = [{"role": "user", "content": "Explain agentic loops briefly."}]

    print("\n🟢 GOOD IMPLEMENTATION:")
    print("─" * 80)

    iterations = 0
    max_iterations = 5  # Safety net only

    while iterations < max_iterations:
        iterations += 1
        print(f"\nIteration {iterations}:")

        response = client.messages.create(
            model=MODEL_NAME,
            max_tokens=MAX_TOKENS,
            messages=messages
        )

        print(f"stop_reason: {response.stop_reason}")

        # ✅ GOOD: Explicit stop_reason evaluation
        if response.stop_reason == "end_turn":
            print("✅ Model completed response (end_turn) - terminating naturally")

            # Extract final response
            text_content = ""
            for block in response.content:
                if hasattr(block, 'text'):
                    text_content += block.text
            print(f"\nFinal response: {text_content}")
            break

        elif response.stop_reason == "tool_use":
            print("✅ Model requested tool use - would execute tools and continue")
            # In real implementation, execute tools here
            break  # For demo purposes

        elif response.stop_reason == "max_tokens":
            print("⚠️  Response truncated - handling max_tokens")
            break

        else:
            print(f"⚠️  Unexpected stop_reason: {response.stop_reason}")
            break

    print("\n✅ ADVANTAGES OF THIS APPROACH:")
    print("   • Reliable and predictable")
    print("   • Architectural best practice")
    print("   • stop_reason directly reflects model state")
    print("   • Clear separation of concerns")


# ============================================================================
# ANTI-PATTERN 2: Iteration Count as Primary Termination
# ============================================================================

def antipattern_2_iteration_cap_primary():
    """
    ❌ ANTI-PATTERN: Using iteration count as the PRIMARY termination condition.

    Why This Fails:
    - Arbitrary limit unrelated to task completion
    - Might terminate before task is done
    - Might continue unnecessarily if task completes early
    - Doesn't reflect actual agent state

    Exam Note: Iteration limits should be SAFETY NETS, not primary control.
    """

    print("\n" + "=" * 80)
    print("❌ ANTI-PATTERN 2: Iteration Count as Primary Termination")
    print("=" * 80)

    print("\n🔴 BAD IMPLEMENTATION:")
    print("─" * 80)

    print("""
# ❌ BAD: Iteration count is the PRIMARY control
for i in range(10):  # Always runs 10 times regardless of completion
    response = client.messages.create(...)

    # Execute tools if present
    if has_tool_use(response):
        execute_tools(response)

    # No check for natural completion!
    # Loop continues for exactly 10 iterations

# PROBLEMS:
# • What if task completes in 3 iterations? Wastes 7 API calls
# • What if task needs 12 iterations? Terminates prematurely
# • Arbitrary number not based on actual task state
# • Ignores stop_reason completely
    """)

    print("\n❌ PROBLEMS WITH THIS APPROACH:")
    print("   • Arbitrary limit unrelated to task state")
    print("   • Can terminate prematurely or run too long")
    print("   • Ignores model's completion signals")
    print("   • Wasteful of API calls and tokens")


def best_practice_2_state_based_termination():
    """
    ✅ BEST PRACTICE: State-based termination with safety limit.

    Why This Works:
    - Primary control based on stop_reason (task state)
    - Iteration limit is a safety net, not primary control
    - Terminates when task actually completes
    - Efficient use of API calls

    Exam Note: This is the CORRECT architecture.
    """

    print("\n" + "=" * 80)
    print("✅ BEST PRACTICE 2: State-Based Termination with Safety Limit")
    print("=" * 80)

    print("\n🟢 GOOD IMPLEMENTATION:")
    print("─" * 80)

    print("""
# ✅ GOOD: stop_reason is PRIMARY, iteration limit is SAFETY
iterations = 0
MAX_ITERATIONS = 20  # Safety net to prevent infinite loops

while iterations < MAX_ITERATIONS:  # Safety condition
    iterations += 1

    response = client.messages.create(...)

    # PRIMARY control: Check stop_reason
    if response.stop_reason == "end_turn":
        # Task completed naturally - terminate
        break

    elif response.stop_reason == "tool_use":
        # Execute tools and continue
        execute_tools(response)
        continue  # Explicitly continue loop

    elif response.stop_reason == "max_tokens":
        # Handle truncation
        handle_truncation()
        break

    # If we reach here with unexpected stop_reason, break
    break

# Check if safety limit triggered (indicates potential issue)
if iterations >= MAX_ITERATIONS:
    logger.warning("Safety limit reached - possible infinite loop")

# ADVANTAGES:
# • Terminates when task actually completes
# • Safety limit prevents infinite loops
# • Efficient - doesn't waste API calls
# • Respects model's completion signals
    """)

    print("\n✅ ADVANTAGES OF THIS APPROACH:")
    print("   • Primary control based on task state (stop_reason)")
    print("   • Iteration limit is safety net only")
    print("   • Terminates efficiently when task completes")
    print("   • Safety limit catches unexpected infinite loops")


# ============================================================================
# ANTI-PATTERN 3: Ignoring Tool Result Structure
# ============================================================================

def antipattern_3_malformed_tool_results():
    """
    ❌ ANTI-PATTERN: Returning tool results without proper formatting.

    Why This Fails:
    - Claude expects specific tool_result structure
    - Raw results cause API errors or model confusion
    - Missing tool_use_id breaks the continuation
    - Not following API contract

    Exam Note: Tool result structure is tested on the exam.
    """

    print("\n" + "=" * 80)
    print("❌ ANTI-PATTERN 3: Malformed Tool Results")
    print("=" * 80)

    print("\n🔴 BAD IMPLEMENTATION:")
    print("─" * 80)

    print("""
# ❌ BAD: Passing raw tool output
response = client.messages.create(...)

if response.stop_reason == "tool_use":
    # Get tool use block
    tool_use = response.content[0]

    # Execute tool
    result = execute_tool(tool_use.name, tool_use.input)

    # ❌ WRONG: Passing raw result as string
    messages.append({
        "role": "user",
        "content": str(result)  # This is not the correct format!
    })

# OR EVEN WORSE:
# ❌ Passing result as unstructured text
messages.append({
    "role": "user", 
    "content": f"The tool returned: {result}"
})

# PROBLEMS:
# • Missing tool_result type indicator
# • Missing tool_use_id (required for correlation)
# • Claude can't properly process the result
# • May cause API errors or model confusion
    """)

    print("\n❌ PROBLEMS WITH THIS APPROACH:")
    print("   • Missing required tool_result structure")
    print("   • No tool_use_id for result correlation")
    print("   • Violates API contract")
    print("   • Causes errors or unpredictable behavior")


def best_practice_3_proper_tool_results():
    """
    ✅ BEST PRACTICE: Properly formatted tool results.

    Why This Works:
    - Follows API specification exactly
    - Includes required tool_use_id for correlation
    - Properly typed as tool_result
    - Enables model to process results correctly

    Exam Note: Know the exact structure of tool_result messages.
    """

    print("\n" + "=" * 80)
    print("✅ BEST PRACTICE 3: Properly Formatted Tool Results")
    print("=" * 80)

    print("\n🟢 GOOD IMPLEMENTATION:")
    print("─" * 80)

    print("""
# ✅ GOOD: Proper tool_result structure
response = client.messages.create(...)

if response.stop_reason == "tool_use":
    # First, add the assistant message with tool_use
    messages.append({
        "role": "assistant",
        "content": response.content
    })

    # Extract all tool_use blocks (can be multiple!)
    tool_use_blocks = [
        block for block in response.content 
        if block.type == "tool_use"
    ]

    # Execute all tools and collect results
    tool_results = []
    for tool_use in tool_use_blocks:
        # Execute tool
        result = execute_tool(tool_use.name, tool_use.input)

        # ✅ CORRECT: Proper tool_result format
        tool_results.append({
            "type": "tool_result",           # Required: type indicator
            "tool_use_id": tool_use.id,      # Required: correlation ID
            "content": json.dumps(result)     # Result as JSON string
        })

    # Add tool results as user message
    messages.append({
        "role": "user",
        "content": tool_results  # List of properly formatted tool_results
    })

# ADVANTAGES:
# • Follows API specification exactly
# • Includes all required fields
# • Handles multiple tools correctly
# • Enables proper result processing by model
    """)

    print("\n✅ ADVANTAGES OF THIS APPROACH:")
    print("   • Follows API contract precisely")
    print("   • tool_use_id enables proper correlation")
    print("   • Handles multiple tools correctly")
    print("   • Model can process results properly")


# ============================================================================
# ANTI-PATTERN 4: No Error Handling
# ============================================================================

def antipattern_4_no_error_handling():
    """
    ❌ ANTI-PATTERN: No error handling in agentic loop.

    Why This Fails:
    - API calls can fail (network, rate limits, etc.)
    - Tool execution can fail
    - No graceful degradation
    - Crashes instead of handling errors

    Exam Note: Production systems require comprehensive error handling.
    """

    print("\n" + "=" * 80)
    print("❌ ANTI-PATTERN 4: No Error Handling")
    print("=" * 80)

    print("\n🔴 BAD IMPLEMENTATION:")
    print("─" * 80)

    print("""
# ❌ BAD: No error handling
while True:
    # No try-except - any error crashes the loop
    response = client.messages.create(...)

    if response.stop_reason == "tool_use":
        # No validation - what if tool doesn't exist?
        tool_use = response.content[0]
        result = execute_tool(tool_use.name, tool_use.input)
        # No error handling if tool execution fails

    if response.stop_reason == "end_turn":
        break

# PROBLEMS:
# • Network errors crash the entire loop
# • Rate limiting crashes the loop
# • Tool execution errors crash the loop
# • No retry logic
# • No graceful degradation
# • Production systems would be unreliable
    """)

    print("\n❌ PROBLEMS WITH THIS APPROACH:")
    print("   • Any error crashes the entire system")
    print("   • No retry logic for transient failures")
    print("   • No graceful degradation")
    print("   • Unreliable in production")


def best_practice_4_comprehensive_error_handling():
    """
    ✅ BEST PRACTICE: Comprehensive error handling with retries.

    Why This Works:
    - Handles API errors gracefully
    - Implements retry logic for transient failures
    - Validates tool execution
    - Provides graceful degradation
    - Production-ready reliability

    Exam Note: Error handling is part of production architecture domain.
    """

    print("\n" + "=" * 80)
    print("✅ BEST PRACTICE 4: Comprehensive Error Handling")
    print("=" * 80)

    print("\n🟢 GOOD IMPLEMENTATION:")
    print("─" * 80)

    print("""
import time
from anthropic import APIError, RateLimitError

# ✅ GOOD: Comprehensive error handling
iterations = 0
MAX_ITERATIONS = 20
MAX_RETRIES = 3

while iterations < MAX_ITERATIONS:
    iterations += 1

    # API call with retry logic
    for attempt in range(MAX_RETRIES):
        try:
            response = client.messages.create(...)
            break  # Success - exit retry loop

        except RateLimitError as e:
            # Handle rate limiting with exponential backoff
            if attempt < MAX_RETRIES - 1:
                wait_time = 2 ** attempt
                logger.warning(f"Rate limited, waiting {wait_time}s")
                time.sleep(wait_time)
                continue
            else:
                logger.error("Max retries exceeded for rate limit")
                return handle_rate_limit_failure()

        except APIError as e:
            # Handle other API errors
            logger.error(f"API error: {e}")
            if attempt < MAX_RETRIES - 1:
                continue
            else:
                return handle_api_failure()

        except Exception as e:
            # Catch unexpected errors
            logger.error(f"Unexpected error: {e}")
            return handle_unexpected_error()

    # Handle tool execution with error checking
    if response.stop_reason == "tool_use":
        tool_use_blocks = [
            block for block in response.content 
            if block.type == "tool_use"
        ]

        tool_results = []
        for tool_use in tool_use_blocks:
            try:
                # Validate tool exists
                if not tool_exists(tool_use.name):
                    result = {
                        "error": f"Tool not found: {tool_use.name}"
                    }
                else:
                    # Execute with timeout and error handling
                    result = execute_tool_with_timeout(
                        tool_use.name, 
                        tool_use.input,
                        timeout=30
                    )

            except ToolExecutionError as e:
                # Handle tool execution failures gracefully
                logger.error(f"Tool execution failed: {e}")
                result = {
                    "error": f"Tool execution failed: {str(e)}"
                }

            # Properly format result (even errors)
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": tool_use.id,
                "content": json.dumps(result),
                "is_error": "error" in result
            })

        messages.append({
            "role": "user",
            "content": tool_results
        })
        continue

    elif response.stop_reason == "end_turn":
        return extract_response(response)

# ADVANTAGES:
# • Handles all error types gracefully
# • Implements retry logic with backoff
# • Validates inputs before execution
# • Provides graceful degradation
# • Production-ready reliability
    """)

    print("\n✅ ADVANTAGES OF THIS APPROACH:")
    print("   • Graceful handling of all error types")
    print("   • Retry logic for transient failures")
    print("   • Validation and timeout protection")
    print("   • Production-ready reliability")


# ============================================================================
# CODE PRINTING HELPERS
# ============================================================================

def print_antipattern_1_code():
    """Print anti-pattern 1 code example."""
    print("""
# ❌ ANTI-PATTERN: Natural language parsing for termination

completion_phrases = ["I'm done", "task complete", "finished"]

while iterations < max_iterations:
    response = client.messages.create(...)

    text = extract_text(response)

    # ❌ WRONG: Checking for completion phrases in text
    if any(phrase in text.lower() for phrase in completion_phrases):
        break  # Unreliable!
    """)


def print_best_practice_1_code():
    """Print best practice 1 code example."""
    print("""
# ✅ BEST PRACTICE: stop_reason based termination

while iterations < MAX_ITERATIONS:  # Safety limit
    response = client.messages.create(...)

    # ✅ CORRECT: Check stop_reason explicitly
    if response.stop_reason == "end_turn":
        break  # Natural completion

    elif response.stop_reason == "tool_use":
        execute_tools(response)
        continue
    """)


# ============================================================================
# COMPARISON SUMMARY
# ============================================================================

def print_comparison_summary():
    """Print a comprehensive comparison table."""

    print("\n" + "=" * 80)
    print("📊 ANTI-PATTERNS vs BEST PRACTICES SUMMARY")
    print("=" * 80)

    print("\n┌─────────────────────────────────────────────────────────────────────────┐")
    print("│ #1: LOOP TERMINATION                                                    │")
    print("├─────────────────────────────────────────────────────────────────────────┤")
    print("│ ❌ Anti-pattern: Parse natural language for 'done' signals             │")
    print("│ ✅ Best Practice: Evaluate stop_reason explicitly                      │")
    print("└─────────────────────────────────────────────────────────────────────────┘")

    print("\n┌─────────────────────────────────────────────────────────────────────────┐")
    print("│ #2: ITERATION CONTROL                                                   │")
    print("├─────────────────────────────────────────────────────────────────────────┤")
    print("│ ❌ Anti-pattern: Iteration count as PRIMARY termination                │")
    print("│ ✅ Best Practice: State-based termination, iteration as safety         │")
    print("└─────────────────────────────────────────────────────────────────────────┘")

    print("\n┌─────────────────────────────────────────────────────────────────────────┐")
    print("│ #3: TOOL RESULTS                                                        │")
    print("├─────────────────────────────────────────────────────────────────────────┤")
    print("│ ❌ Anti-pattern: Raw tool output without proper structure              │")
    print("│ ✅ Best Practice: Properly formatted tool_result with tool_use_id      │")
    print("└─────────────────────────────────────────────────────────────────────────┘")

    print("\n┌─────────────────────────────────────────────────────────────────────────┐")
    print("│ #4: ERROR HANDLING                                                      │")
    print("├─────────────────────────────────────────────────────────────────────────┤")
    print("│ ❌ Anti-pattern: No error handling or retry logic                      │")
    print("│ ✅ Best Practice: Comprehensive error handling with retries            │")
    print("└─────────────────────────────────────────────────────────────────────────┘")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Run all Day 4 anti-pattern demonstrations."""

    print("\n" + "=" * 80)
    print("DAY 4: ANTI-PATTERNS vs BEST PRACTICES")
    print("=" * 80)

    # Anti-pattern 1 vs Best Practice 1
    antipattern_1_natural_language_termination()
    best_practice_1_stop_reason_termination()

    # Anti-pattern 2 vs Best Practice 2
    antipattern_2_iteration_cap_primary()
    best_practice_2_state_based_termination()

    # Anti-pattern 3 vs Best Practice 3
    antipattern_3_malformed_tool_results()
    best_practice_3_proper_tool_results()

    # Anti-pattern 4 vs Best Practice 4
    antipattern_4_no_error_handling()
    best_practice_4_comprehensive_error_handling()

    # Summary
    print_comparison_summary()

    print("\n\n" + "=" * 80)
    print("✅ Day 4 Complete!")
    print("=" * 80)
    print("\n📚 Key Exam Takeaways:")
    print("   1. stop_reason > natural language parsing")
    print("   2. State-based termination > iteration counting")
    print("   3. Proper tool_result structure is required")
    print("   4. Production systems need comprehensive error handling")
    print("\n⚠️  Exam Warning:")
    print("   The exam WILL present anti-pattern scenarios.")
    print("   You must recognize them and choose the correct alternative.")


if __name__ == "__main__":
    main()