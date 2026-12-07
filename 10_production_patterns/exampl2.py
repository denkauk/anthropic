"""
Structured Error Response Implementation
Demonstrates proper error handling with retry logic and categorization
"""

from dotenv import load_dotenv
import os
import json
import time
from typing import Dict, Any
from anthropic import Anthropic

# CRITICAL: Load environment variables
load_dotenv()

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# Simulated external service state
SERVICE_STATE = {
    "database_available": False,  # Simulates transient failure
    "api_call_count": 0,
    "rate_limit": 3
}

tools = [
    {
        "name": "query_customer_database",
        "description": """Query the customer database to retrieve account information.

Returns customer details including account status, subscription tier, and contact information.
Handles authentication, rate limiting, and connection failures with structured error responses.""",
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "string",
                    "description": "Unique customer identifier. Format: CUST-[8 digit number]. Example: CUST-00123456"
                },
                "fields": {
                    "type": "array",
                    "description": "Specific fields to retrieve. Available: account_status, subscription_tier, email, phone, created_date",
                    "items": {"type": "string"}
                }
            },
            "required": ["customer_id"]
        }
    },
    {
        "name": "send_notification",
        "description": """Send notification to customer via email or SMS.

Requires valid customer contact information and handles delivery failures with retry logic.""",
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "string",
                    "description": "Target customer identifier"
                },
                "channel": {
                    "type": "string",
                    "enum": ["email", "sms"],
                    "description": "Notification delivery channel"
                },
                "message": {
                    "type": "string",
                    "description": "Notification message content. Max 500 characters."
                }
            },
            "required": ["customer_id", "channel", "message"]
        }
    }
]


def create_error_response(
        category: str,
        message: str,
        is_retryable: bool,
        details: Dict[str, Any] = None
) -> str:
    """
    Create standardized structured error response

    Args:
        category: Error classification (authentication, validation, network, rate_limit, system)
        message: Human-readable error description
        is_retryable: Whether retry might succeed
        details: Additional technical context

    Returns:
        JSON-formatted error string
    """
    error_obj = {
        "success": False,
        "errorCategory": category,
        "isRetryable": is_retryable,
        "message": message,
        "timestamp": time.time()
    }

    if details:
        error_obj["details"] = details

    return json.dumps(error_obj, indent=2)


def create_success_response(data: Dict[str, Any]) -> str:
    """Create standardized success response"""
    response_obj = {
        "success": True,
        "data": data,
        "timestamp": time.time()
    }
    return json.dumps(response_obj, indent=2)


def execute_query_customer_database(customer_id: str, fields: list = None) -> tuple[str, bool]:
    """
    Simulate database query with multiple failure scenarios

    Returns:
        Tuple of (response_string, is_error_flag)
    """
    # Validation error (permanent)
    if not customer_id.startswith("CUST-"):
        return (
            create_error_response(
                category="validation",
                message=f"Invalid customer_id format: {customer_id}",
                is_retryable=False,
                details={
                    "expected_format": "CUST-[8 digits]",
                    "received": customer_id,
                    "validation_rule": "Must start with 'CUST-' prefix"
                }
            ),
            True  # is_error flag
        )

    # Simulate database connection issue (transient)
    if not SERVICE_STATE["database_available"]:
        # Auto-recover after first attempt (simulating retry success)
        SERVICE_STATE["database_available"] = True

        return (
            create_error_response(
                category="network",
                message="Database connection timeout",
                is_retryable=True,
                details={
                    "timeout_seconds": 30,
                    "endpoint": "postgres://prod-db.internal:5432",
                    "suggested_action": "Retry request after brief delay"
                }
            ),
            True
        )

    # Rate limiting (transient with backoff)
    SERVICE_STATE["api_call_count"] += 1
    if SERVICE_STATE["api_call_count"] > SERVICE_STATE["rate_limit"]:
        return (
            create_error_response(
                category="rate_limit",
                message="API rate limit exceeded",
                is_retryable=True,
                details={
                    "limit": SERVICE_STATE["rate_limit"],
                    "window_seconds": 60,
                    "retry_after_seconds": 15,
                    "current_count": SERVICE_STATE["api_call_count"]
                }
            ),
            True
        )

    # Success case
    mock_data = {
        "customer_id": customer_id,
        "account_status": "active",
        "subscription_tier": "premium",
        "email": f"{customer_id.lower()}@example.com",
        "created_date": "2023-01-15"
    }

    # Filter fields if requested
    if fields:
        mock_data = {k: v for k, v in mock_data.items() if k in fields or k == "customer_id"}

    return (create_success_response(mock_data), False)


def execute_send_notification(customer_id: str, channel: str, message: str) -> tuple[str, bool]:
    """Simulate notification sending with validation"""

    # Message length validation (permanent error)
    if len(message) > 500:
        return (
            create_error_response(
                category="validation",
                message="Message exceeds maximum length",
                is_retryable=False,
                details={
                    "max_length": 500,
                    "actual_length": len(message),
                    "overflow_chars": len(message) - 500
                }
            ),
            True
        )

    # Success
    return (
        create_success_response({
            "notification_id": f"NOTIF-{int(time.time())}",
            "customer_id": customer_id,
            "channel": channel,
            "status": "delivered"
        }),
        False
    )


def process_tool_call(tool_name: str, tool_input: dict) -> tuple[str, bool]:
    """
    Route tool calls to appropriate handlers

    Returns:
        Tuple of (result_content, is_error_flag)
    """
    try:
        if tool_name == "query_customer_database":
            return execute_query_customer_database(
                tool_input["customer_id"],
                tool_input.get("fields")
            )
        elif tool_name == "send_notification":
            return execute_send_notification(
                tool_input["customer_id"],
                tool_input["channel"],
                tool_input["message"]
            )
        else:
            return (
                create_error_response(
                    category="system",
                    message=f"Unknown tool: {tool_name}",
                    is_retryable=False
                ),
                True
            )
    except Exception as e:
        # Catch-all for unexpected errors
        return (
            create_error_response(
                category="system",
                message=f"Internal tool execution error: {str(e)}",
                is_retryable=False,
                details={"exception_type": type(e).__name__}
            ),
            True
        )


def run_error_handling_demo():
    """Demonstrate structured error handling with self-correction"""

    user_message = """I need to look up customer INVALID-123 and send them an email notification 
    saying "Thank you for your continued business with our premium service."""

    print("=" * 80)
    print("STRUCTURED ERROR HANDLING DEMONSTRATION")
    print("=" * 80)
    print(f"\nUser Request:\n{user_message}\n")
    print("Note: Request contains invalid customer ID format to trigger validation error\n")

    messages = [{"role": "user", "content": user_message}]
    iteration = 0
    max_iterations = 5

    while iteration < max_iterations:
        iteration += 1
        print(f"\n{'=' * 80}")
        print(f"ITERATION {iteration}")
        print(f"{'=' * 80}\n")

        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=4096,
            tools=tools,
            messages=messages
        )

        print(f"Stop Reason: {response.stop_reason}\n")

        if response.stop_reason == "end_turn":
            # Extract final response
            final_text = next(
                (block.text for block in response.content if hasattr(block, "text")),
                "No response"
            )
            print(f"Final Response:\n{final_text}")
            break

        if response.stop_reason == "tool_use":
            # Process tool calls
            tool_results_content = []

            for block in response.content:
                if block.type == "tool_use":
                    print(f"Tool: {block.name}")
                    print(f"Input: {json.dumps(block.input, indent=2)}\n")

                    # Execute tool
                    result_content, is_error = process_tool_call(block.name, block.input)

                    print(f"Result (is_error={is_error}):")
                    print(f"{result_content}\n")

                    # Build tool result with proper is_error flag
                    tool_results_content.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result_content,
                        "is_error": is_error  # CRITICAL: Structured error signaling
                    })

            # Continue conversation
            messages.append({"role": "assistant", "content": response.content})
            messages.append({"role": "user", "content": tool_results_content})
        else:
            print(f"Unexpected stop reason: {response.stop_reason}")
            break

    print(f"\n{'=' * 80}")
    print(f"Completed in {iteration} iterations")
    print(f"{'=' * 80}")


if __name__ == "__main__":
    run_error_handling_demo()