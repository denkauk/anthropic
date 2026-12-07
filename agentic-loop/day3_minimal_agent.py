"""
Day 3: Minimal Agentic Loop - Production-Ready Agent SDK Pattern

This module implements a clean, minimal, production-ready agentic loop using
proper design patterns: state management, tool registry, and modular architecture.

Key Learning Objectives:
1. Understand the complete agent architecture
2. Implement tool registry pattern for extensibility
3. Build proper state management system
4. Create reusable agent components

Exam Note: This represents the FOUNDATION for building production agents.
Understanding this architecture is critical for the certification exam.
"""

import os
import json
from typing import List, Dict, Any, Optional, Callable, Protocol
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from enum import Enum

# CRITICAL: Load environment variables FIRST
from dotenv import load_dotenv

load_dotenv()

from anthropic import Anthropic
from anthropic.types import Message, TextBlock, ToolUseBlock

# ============================================================================
# CONFIGURATION
# ============================================================================

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
MODEL_NAME = os.getenv("ANTHROPIC_MODEL", "claude-haiku-4-5")
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "4096"))
MAX_ITERATIONS = 20


# ============================================================================
# TOOL INTERFACE & REGISTRY PATTERN
# ============================================================================

class Tool(Protocol):
    """
    Protocol defining the interface for all tools.

    Exam Note: Using Protocol for duck typing - tools must implement these methods.
    """

    @property
    def name(self) -> str:
        """Unique tool identifier."""
        ...

    @property
    def description(self) -> str:
        """Human-readable description for the model."""
        ...

    @property
    def input_schema(self) -> Dict[str, Any]:
        """JSON Schema defining tool inputs."""
        ...

    def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute the tool with provided inputs."""
        ...


class BaseTool(ABC):
    """
    Abstract base class for tools with common functionality.

    Exam Note: Inheritance pattern for shared behavior.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        pass

    @property
    @abstractmethod
    def input_schema(self) -> Dict[str, Any]:
        pass

    @abstractmethod
    def execute(self, **kwargs) -> Dict[str, Any]:
        pass

    def to_anthropic_format(self) -> Dict[str, Any]:
        """Convert tool definition to Anthropic API format."""
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.input_schema
        }


# ============================================================================
# CONCRETE TOOL IMPLEMENTATIONS
# ============================================================================

class CalculatorTool(BaseTool):
    """Simple calculator tool for mathematical operations."""

    @property
    def name(self) -> str:
        return "calculate"

    @property
    def description(self) -> str:
        return "Perform basic mathematical calculations. Supports addition, subtraction, multiplication, and division."

    @property
    def input_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "operation": {
                    "type": "string",
                    "enum": ["add", "subtract", "multiply", "divide"],
                    "description": "The mathematical operation to perform"
                },
                "a": {
                    "type": "number",
                    "description": "First operand"
                },
                "b": {
                    "type": "number",
                    "description": "Second operand"
                }
            },
            "required": ["operation", "a", "b"]
        }

    def execute(self, operation: str, a: float, b: float) -> Dict[str, Any]:
        """Execute calculation."""
        try:
            if operation == "add":
                result = a + b
            elif operation == "subtract":
                result = a - b
            elif operation == "multiply":
                result = a * b
            elif operation == "divide":
                if b == 0:
                    return {"error": "Division by zero"}
                result = a / b
            else:
                return {"error": f"Unknown operation: {operation}"}

            return {
                "operation": operation,
                "a": a,
                "b": b,
                "result": result
            }
        except Exception as e:
            return {"error": str(e)}


class TextAnalysisTool(BaseTool):
    """Analyze text for word count, character count, etc."""

    @property
    def name(self) -> str:
        return "analyze_text"

    @property
    def description(self) -> str:
        return "Analyze text to get statistics like word count, character count, and sentence count."

    @property
    def input_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "text": {
                    "type": "string",
                    "description": "The text to analyze"
                }
            },
            "required": ["text"]
        }

    def execute(self, text: str) -> Dict[str, Any]:
        """Execute text analysis."""
        return {
            "character_count": len(text),
            "word_count": len(text.split()),
            "sentence_count": text.count('.') + text.count('!') + text.count('?'),
            "line_count": len(text.split('\n'))
        }


class ToolRegistry:
    """
    Central registry for managing tools.

    Exam Note: Registry pattern provides centralized tool management and lookup.
    """

    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        """Register a tool."""
        self._tools[tool.name] = tool
        print(f"✓ Registered tool: {tool.name}")

    def get(self, name: str) -> Optional[BaseTool]:
        """Get a tool by name."""
        return self._tools.get(name)

    def get_all_definitions(self) -> List[Dict[str, Any]]:
        """Get all tool definitions in Anthropic format."""
        return [tool.to_anthropic_format() for tool in self._tools.values()]

    def execute(self, name: str, **kwargs) -> Dict[str, Any]:
        """Execute a tool by name."""
        tool = self.get(name)
        if not tool:
            return {"error": f"Tool not found: {name}"}

        try:
            return tool.execute(**kwargs)
        except Exception as e:
            return {"error": f"Tool execution failed: {str(e)}"}

    @property
    def tool_names(self) -> List[str]:
        """Get list of registered tool names."""
        return list(self._tools.keys())


# ============================================================================
# STATE MANAGEMENT
# ============================================================================

@dataclass
class ConversationState:
    """
    Manages conversation state across agent loop iterations.

    Exam Note: Explicit state management is a best practice for production agents.
    """
    messages: List[Dict[str, Any]] = field(default_factory=list)
    iterations: int = 0
    total_input_tokens: int = 0
    total_output_tokens: int = 0
    tool_calls_count: int = 0

    def add_user_message(self, content: Any) -> None:
        """Add a user message to the conversation."""
        self.messages.append({
            "role": "user",
            "content": content
        })

    def add_assistant_message(self, content: List[Any]) -> None:
        """Add an assistant message to the conversation."""
        self.messages.append({
            "role": "assistant",
            "content": content
        })

    def update_token_usage(self, input_tokens: int, output_tokens: int) -> None:
        """Update token usage statistics."""
        self.total_input_tokens += input_tokens
        self.total_output_tokens += output_tokens

    @property
    def total_tokens(self) -> int:
        """Get total tokens used."""
        return self.total_input_tokens + self.total_output_tokens

    def get_summary(self) -> Dict[str, Any]:
        """Get state summary for logging."""
        return {
            "iterations": self.iterations,
            "messages": len(self.messages),
            "tool_calls": self.tool_calls_count,
            "total_tokens": self.total_tokens,
            "input_tokens": self.total_input_tokens,
            "output_tokens": self.total_output_tokens
        }


# ============================================================================
# MINIMAL AGENT IMPLEMENTATION
# ============================================================================

class MinimalAgent:
    """
    Minimal production-ready agentic loop implementation.

    This is the CORE pattern for building Claude agents:
    1. Initialize with tools and configuration
    2. Maintain conversation state
    3. Execute loop with stop_reason evaluation
    4. Handle tool execution
    5. Return final response

    Exam Critical: This architecture is the foundation for all agent patterns.
    """

    def __init__(
            self,
            api_key: Optional[str] = None,
            model: str = MODEL_NAME,
            max_tokens: int = MAX_TOKENS,
            max_iterations: int = MAX_ITERATIONS,
            system_prompt: Optional[str] = None
    ):
        """
        Initialize the agent.

        Args:
            api_key: Anthropic API key (defaults to env var)
            model: Model name to use
            max_tokens: Maximum tokens per response
            max_iterations: Safety limit for loop iterations
            system_prompt: Optional system prompt
        """
        self.api_key = api_key or ANTHROPIC_API_KEY
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY required")

        self.client = Anthropic(api_key=self.api_key)
        self.model = model
        self.max_tokens = max_tokens
        self.max_iterations = max_iterations
        self.system_prompt = system_prompt

        # Initialize tool registry
        self.tool_registry = ToolRegistry()

        # State
        self.state: Optional[ConversationState] = None

    def register_tool(self, tool: BaseTool) -> None:
        """Register a tool with the agent."""
        self.tool_registry.register(tool)

    def _execute_tools(self, tool_use_blocks: List[ToolUseBlock]) -> List[Dict[str, Any]]:
        """
        Execute all tool calls from a response.

        Exam Note: This handles the tool execution phase of the loop.
        """
        tool_results = []

        for tool_use in tool_use_blocks:
            self.state.tool_calls_count += 1

            print(f"\n  🔧 Executing tool: {tool_use.name}")
            print(f"     Input: {json.dumps(tool_use.input, indent=2)}")

            # Execute tool via registry
            result = self.tool_registry.execute(tool_use.name, **tool_use.input)

            print(f"     Output: {json.dumps(result, indent=2)}")

            # Format result for Claude
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": tool_use.id,
                "content": json.dumps(result)
            })

        return tool_results

    def _extract_text_response(self, content: List[Any]) -> str:
        """Extract text from response content blocks."""
        text_parts = []
        for block in content:
            if isinstance(block, TextBlock):
                text_parts.append(block.text)
        return "\n".join(text_parts)

    def run(self, user_message: str, verbose: bool = True) -> str:
        """
        Run the agentic loop for a user message.

        This is the MAIN execution method demonstrating the complete pattern:
        1. Initialize state
        2. Loop with stop_reason evaluation
        3. Handle tool_use and end_turn appropriately
        4. Return final response

        Exam Critical: This is the pattern you must understand thoroughly.

        Args:
            user_message: The user's query
            verbose: Whether to print detailed logs

        Returns:
            The agent's final text response
        """
        # Initialize state
        self.state = ConversationState()
        self.state.add_user_message(user_message)

        if verbose:
            print("\n" + "=" * 80)
            print("🤖 MINIMAL AGENT EXECUTION")
            print("=" * 80)
            print(f"\n📝 Query: {user_message}\n")

        final_response = ""

        # ====================================================================
        # MAIN AGENTIC LOOP
        #
        # Exam Note: This is the minimal viable pattern:
        # - Loop until end_turn or max iterations
        # - Check stop_reason explicitly
        # - Handle tool_use by executing and continuing
        # - Terminate on end_turn
        # ====================================================================

        while self.state.iterations < self.max_iterations:
            self.state.iterations += 1

            if verbose:
                print(f"\n{'─' * 80}")
                print(f"🔄 Iteration {self.state.iterations}")
                print(f"{'─' * 80}")

            # Make API call
            try:
                request_params = {
                    "model": self.model,
                    "max_tokens": self.max_tokens,
                    "messages": self.state.messages
                }

                # Add tools if any are registered
                if self.tool_registry.tool_names:
                    request_params["tools"] = self.tool_registry.get_all_definitions()

                # Add system prompt if provided
                if self.system_prompt:
                    request_params["system"] = self.system_prompt

                response: Message = self.client.messages.create(**request_params)

                # Update token usage
                self.state.update_token_usage(
                    response.usage.input_tokens,
                    response.usage.output_tokens
                )

                if verbose:
                    print(f"   Stop Reason: {response.stop_reason}")
                    print(f"   Tokens: {response.usage.input_tokens} in, {response.usage.output_tokens} out")

            except Exception as e:
                print(f"\n❌ Error: {e}")
                return f"Error: {str(e)}"

            # ================================================================
            # STOP_REASON EVALUATION (Critical Exam Pattern)
            # ================================================================

            if response.stop_reason == "tool_use":
                # Model wants to use tools - execute and continue
                if verbose:
                    print("   → Tool use requested")

                # Add assistant message
                self.state.add_assistant_message(response.content)

                # Extract tool use blocks
                tool_use_blocks = [
                    block for block in response.content
                    if block.type == "tool_use"
                ]

                # Execute tools
                tool_results = self._execute_tools(tool_use_blocks)

                # Add tool results to conversation
                self.state.add_user_message(tool_results)

                # Continue loop
                continue

            elif response.stop_reason == "end_turn":
                # Model completed its response - terminate
                if verbose:
                    print("   → Task completed")

                # Add final assistant message
                self.state.add_assistant_message(response.content)

                # Extract text response
                final_response = self._extract_text_response(response.content)

                # Terminate loop
                break

            elif response.stop_reason == "max_tokens":
                # Response truncated
                if verbose:
                    print("   → Max tokens reached (truncated)")

                final_response = self._extract_text_response(response.content)
                final_response += "\n\n[Response truncated due to token limit]"
                break

            else:
                # Unexpected stop_reason
                if verbose:
                    print(f"   → Unexpected stop_reason: {response.stop_reason}")
                break

        # Check if max iterations reached
        if self.state.iterations >= self.max_iterations:
            if verbose:
                print(f"\n⚠️  Max iterations ({self.max_iterations}) reached")
            final_response += "\n\n[Max iterations reached]"

        # Print summary
        if verbose:
            print("\n" + "=" * 80)
            print("📊 EXECUTION SUMMARY")
            print("=" * 80)
            summary = self.state.get_summary()
            for key, value in summary.items():
                print(f"   {key}: {value}")

            print("\n" + "=" * 80)
            print("📄 FINAL RESPONSE")
            print("=" * 80)
            print(final_response)

        return final_response


# ============================================================================
# DEMONSTRATION & EXAMPLES
# ============================================================================

def demo_basic_usage():
    """Demonstrate basic agent usage."""
    print("\n" + "=" * 80)
    print("DEMO 1: Basic Agent Usage (No Tools)")
    print("=" * 80)

    agent = MinimalAgent()
    response = agent.run("Explain what an agentic loop is in 2 sentences.")


def demo_with_calculator():
    """Demonstrate agent with calculator tool."""
    print("\n\n" + "=" * 80)
    print("DEMO 2: Agent with Calculator Tool")
    print("=" * 80)

    agent = MinimalAgent()
    agent.register_tool(CalculatorTool())

    response = agent.run(
        "What is 47 multiplied by 23? Then add 100 to that result."
    )


def demo_with_multiple_tools():
    """Demonstrate agent with multiple tools."""
    print("\n\n" + "=" * 80)
    print("DEMO 3: Agent with Multiple Tools")
    print("=" * 80)

    agent = MinimalAgent(
        system_prompt="You are a helpful assistant with access to calculation and text analysis tools."
    )

    # Register multiple tools
    agent.register_tool(CalculatorTool())
    agent.register_tool(TextAnalysisTool())

    response = agent.run(
        "Calculate 15 times 8, then analyze the text 'The quick brown fox jumps over the lazy dog.'"
    )


def demo_custom_tool():
    """Demonstrate creating and using a custom tool."""
    print("\n\n" + "=" * 80)
    print("DEMO 4: Custom Tool Implementation")
    print("=" * 80)

    # Define custom tool
    class ReverseStringTool(BaseTool):
        @property
        def name(self) -> str:
            return "reverse_string"

        @property
        def description(self) -> str:
            return "Reverse a string of text."

        @property
        def input_schema(self) -> Dict[str, Any]:
            return {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "The text to reverse"
                    }
                },
                "required": ["text"]
            }

        def execute(self, text: str) -> Dict[str, Any]:
            return {
                "original": text,
                "reversed": text[::-1]
            }

    # Use custom tool
    agent = MinimalAgent()
    agent.register_tool(ReverseStringTool())

    response = agent.run("Reverse the string 'Hello World'")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Run all Day 3 demonstrations."""

    print("\n" + "=" * 80)
    print("DAY 3: MINIMAL AGENTIC LOOP - PRODUCTION AGENT PATTERN")
    print("=" * 80)

    # Run all demos
    demo_basic_usage()
    demo_with_calculator()
    demo_with_multiple_tools()
    demo_custom_tool()

    print("\n\n" + "=" * 80)
    print("✅ Day 3 Complete!")
    print("=" * 80)
    print("\n📚 Key Takeaways:")
    print("   1. Tool Registry pattern enables extensibility")
    print("   2. State management provides observability")
    print("   3. stop_reason evaluation is still primary control")
    print("   4. Modular design separates concerns cleanly")
    print("   5. This pattern scales to complex production systems")
    print("\n🎯 Exam Focus:")
    print("   - Understand tool registration and execution flow")
    print("   - Know when to use each component (registry, state, agent)")
    print("   - Recognize this pattern in exam scenarios")


if __name__ == "__main__":
    main()