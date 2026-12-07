import os
import json
from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """Streaming with tools use for complex interactions."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("STREAMING WITH TOOL USE")
    print("=" * 80)

    # Define app_tools
    tools = [
        {
            "name": "calculate",
            "description": "Perform mathematical calculations. Supports addition, subtraction, multiplication, division.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "operation": {
                        "type": "string",
                        "enum": ["add", "subtract", "multiply", "divide"],
                        "description": "The mathematical operation to perform"
                    },
                    "operand1": {
                        "type": "number",
                        "description": "First number"
                    },
                    "operand2": {
                        "type": "number",
                        "description": "Second number"
                    }
                },
                "required": ["operation", "operand1", "operand2"]
            }
        }
    ]

    user_message = "I need to calculate the total cost: $1,250 for hardware plus $890 for software, then add 8.5% tax."

    print(f"User: {user_message}\n")
    print("Streaming response with tools use:\n")
    print("-" * 80)

    tool_uses = []
    text_content = ""

    with client.messages.stream(
            model="claude-haiku-4-5",
            max_tokens=2048,
            tools=tools,
            messages=[{"role": "user", "content": user_message}]
    ) as stream:
        for event in stream:
            if event.type == "content_block_start":
                if event.content_block.type == "tool_use":
                    print(f"\n[Tool Use Detected: {event.content_block.name}]")
                    tool_uses.append({
                        "id": event.content_block.id,
                        "name": event.content_block.name,
                        "input": {}
                    })

            elif event.type == "content_block_delta":
                if hasattr(event.delta, 'text'):
                    print(event.delta.text, end="", flush=True)
                    text_content += event.delta.text
                elif hasattr(event.delta, 'partial_json'):
                    # Tool input being streamed
                    pass

            elif event.type == "content_block_stop":
                if event.index < len(stream.current_message_snapshot.content):
                    block = stream.current_message_snapshot.content[event.index]
                    if block.type == "tool_use":
                        print(f"\n[Tool Input: {json.dumps(block.input, indent=2)}]")
                        # Update tool_uses with complete input
                        for tool_use in tool_uses:
                            if tool_use["id"] == block.id:
                                tool_use["input"] = block.input

        final_message = stream.get_final_message()

    print("\n" + "-" * 80)
    print(f"Stop Reason: {final_message.stop_reason}")

    # If app_tools were used, simulate execution and continue
    if final_message.stop_reason == "tool_use" and tool_uses:
        print("\nExecuting app_tools and continuing conversation...")

        # Simulate tools execution
        tool_results = []
        for tool_use in tool_uses:
            if tool_use["name"] == "calculate":
                inp = tool_use["input"]
                operations = {
                    "add": lambda a, b: a + b,
                    "subtract": lambda a, b: a - b,
                    "multiply": lambda a, b: a * b,
                    "divide": lambda a, b: a / b if b != 0 else "Error: Division by zero"
                }
                result = operations[inp["operation"]](inp["operand1"], inp["operand2"])
                tool_results.append({
                    "tool_use_id": tool_use["id"],
                    "content": str(result)
                })
                print(f"  {inp['operation']}({inp['operand1']}, {inp['operand2']}) = {result}")

        # Continue conversation with tools results
        print("\nFinal answer:\n" + "-" * 80)

        with client.messages.stream(
                model="claude-haiku-4-5",
                max_tokens=1024,
                tools=tools,
                messages=[
                    {"role": "user", "content": user_message},
                    {"role": "assistant", "content": final_message.content},
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "tool_result",
                                "tool_use_id": tr["tool_use_id"],
                                "content": tr["content"]
                            }
                            for tr in tool_results
                        ]
                    }
                ]
        ) as continuation_stream:
            for text in continuation_stream.text_stream:
                print(text, end="", flush=True)

            final_answer = continuation_stream.get_final_message()

        print("\n" + "-" * 80)
        print("COMPLETE INTERACTION SUMMARY:")
        print(f"  Initial Request Tokens: {final_message.usage.input_tokens + final_message.usage.output_tokens}")
        print(f"  Final Answer Tokens: {final_answer.usage.input_tokens + final_answer.usage.output_tokens}")
        print(
            f"  Total Tokens: {final_message.usage.input_tokens + final_message.usage.output_tokens + final_answer.usage.input_tokens + final_answer.usage.output_tokens}")
        print(f"  Tools Used: {len(tool_uses)}")

    print("=" * 80)


if __name__ == "__main__":
    main()