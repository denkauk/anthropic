"""
Tool Definition Best Practices - Production Implementation
Demonstrates rich nested schemas with comprehensive descriptions
"""

from dotenv import load_dotenv
import os
import json
from anthropic import Anthropic

# CRITICAL: Load environment variables first
load_dotenv()

# Initialize Anthropic client with API key from environment
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# Define a complex tool with deeply nested schema and rich descriptions
tools = [
    {
        "name": "schedule_deployment",
        "description": """Schedule a production deployment with comprehensive validation and rollback configuration.

This tool handles enterprise deployment workflows including:
- Multi-stage environment progression (dev → staging → production)
- Automated rollback triggers based on health metrics
- Approval gate configuration for compliance

Use this tool when users request deployment scheduling, release planning, or production rollout configuration.
Do NOT use for simple file operations or local development tasks.""",
        "input_schema": {
            "type": "object",
            "properties": {
                "deployment_id": {
                    "type": "string",
                    "description": "Unique deployment identifier. Format: dep-[environment]-[timestamp]. Example: dep-prod-20240315T143000Z. Must be globally unique across all environments."
                },
                "target_environment": {
                    "type": "string",
                    "enum": ["development", "staging", "production"],
                    "description": "Target deployment environment. Production deployments require additional approval_config."
                },
                "schedule": {
                    "type": "object",
                    "description": "Deployment timing configuration with timezone-aware scheduling",
                    "properties": {
                        "start_time": {
                            "type": "string",
                            "description": "Deployment start time in ISO 8601 format with timezone. Example: 2024-03-15T14:30:00-07:00. Must be at least 1 hour in the future."
                        },
                        "maintenance_window_minutes": {
                            "type": "integer",
                            "description": "Expected maintenance window duration in minutes. Valid range: 15-480. Determines automatic rollback timeout."
                        }
                    },
                    "required": ["start_time", "maintenance_window_minutes"]
                },
                "rollback_config": {
                    "type": "object",
                    "description": "Automated rollback configuration based on health metrics and error thresholds",
                    "properties": {
                        "auto_rollback_enabled": {
                            "type": "boolean",
                            "description": "Enable automatic rollback on threshold breach. Required true for production environments."
                        },
                        "health_check_endpoint": {
                            "type": "string",
                            "description": "HTTP endpoint for health validation. Format: https://[domain]/[path]. Must return 200 status for healthy state."
                        },
                        "error_rate_threshold_percent": {
                            "type": "number",
                            "description": "Error rate percentage triggering rollback. Valid range: 0.1-25.0. Recommended: 5.0 for production."
                        },
                        "metric_evaluation_window_seconds": {
                            "type": "integer",
                            "description": "Time window for metric aggregation in seconds. Valid values: 60, 120, 300, 600. Shorter windows enable faster rollback."
                        }
                    },
                    "required": [
                        "auto_rollback_enabled",
                        "health_check_endpoint",
                        "error_rate_threshold_percent"
                    ]
                },
                "approval_config": {
                    "type": "object",
                    "description": "Manual approval gate configuration. Required for production environment deployments to ensure compliance.",
                    "properties": {
                        "required_approvers": {
                            "type": "array",
                            "description": "List of email addresses for required approvers. Must be valid corporate email format. Minimum 2 approvers for production.",
                            "items": {
                                "type": "string"
                            }
                        },
                        "approval_timeout_hours": {
                            "type": "integer",
                            "description": "Hours until approval request expires. Valid range: 1-72. Default: 24."
                        }
                    },
                    "required": ["required_approvers"]
                }
            },
            "required": [
                "deployment_id",
                "target_environment",
                "schedule",
                "rollback_config"
            ]
        }
    }
]


def process_tool_call(tool_name: str, tool_input: dict) -> str:
    """
    Simulate tool execution with validation

    In production, this would:
    - Validate all input constraints
    - Execute deployment scheduling API calls
    - Return structured success/failure responses
    """
    if tool_name == "schedule_deployment":
        # Validate production-specific requirements
        if tool_input["target_environment"] == "production":
            if "approval_config" not in tool_input:
                return json.dumps({
                    "status": "error",
                    "message": "Production deployments require approval_config"
                })

        # Simulate successful scheduling
        return json.dumps({
            "status": "success",
            "deployment_id": tool_input["deployment_id"],
            "scheduled_time": tool_input["schedule"]["start_time"],
            "approval_required": "approval_config" in tool_input,
            "message": f"Deployment scheduled for {tool_input['target_environment']}"
        })

    return json.dumps({"status": "error", "message": "Unknown tool"})


def run_tool_example():
    """Execute a complete tool-calling workflow"""

    user_message = """I need to schedule a production deployment for our API service tomorrow at 2 PM Pacific time. 
    The deployment ID should be dep-prod-20240316T140000Z. 
    Set up automatic rollback if error rates exceed 3%, checking our health endpoint at https://api.example.com/health every 60 seconds.
    Require approval from engineering@example.com and ops@example.com with a 48-hour approval window."""

    print("=" * 80)
    print("TOOL CALLING WORKFLOW: Complex Nested Schema Example")
    print("=" * 80)
    print(f"\nUser Request:\n{user_message}\n")

    # Initial request to Claude
    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=4096,
        tools=tools,
        messages=[
            {"role": "user", "content": user_message}
        ]
    )

    print(f"Initial Response - Stop Reason: {response.stop_reason}\n")

    # Process tool calls in agentic loop
    while response.stop_reason == "tool_use":
        # Extract tool use blocks
        tool_use_blocks = [block for block in response.content if block.type == "tool_use"]

        if not tool_use_blocks:
            break

        # Build tool results for continuation
        tool_results = []

        for tool_use in tool_use_blocks:
            print(f"Tool Called: {tool_use.name}")
            print(f"Tool Input (formatted):\n{json.dumps(tool_use.input, indent=2)}\n")

            # Execute tool
            result = process_tool_call(tool_use.name, tool_use.input)
            print(f"Tool Result:\n{result}\n")

            tool_results.append({
                "type": "tool_result",
                "tool_use_id": tool_use.id,
                "content": result
            })

        # Continue conversation with tool results
        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=4096,
            tools=tools,
            messages=[
                {"role": "user", "content": user_message},
                {"role": "assistant", "content": response.content},
                {"role": "user", "content": tool_results}
            ]
        )

        print(f"Continuation Response - Stop Reason: {response.stop_reason}\n")

    # Extract final text response
    final_response = next(
        (block.text for block in response.content if hasattr(block, "text")),
        "No text response"
    )

    print("=" * 80)
    print("FINAL ASSISTANT RESPONSE")
    print("=" * 80)
    print(final_response)


if __name__ == "__main__":
    run_tool_example()