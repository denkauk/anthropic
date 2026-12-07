"""
Dynamic Tool Scoping Implementation
Demonstrates session-based and role-based tool provisioning
"""

from dotenv import load_dotenv
import os
import json
from typing import List, Dict, Any
from anthropic import Anthropic
from enum import Enum

load_dotenv()
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


# Session state management
class WorkflowState(Enum):
    UNAUTHENTICATED = "unauthenticated"
    AUTHENTICATED = "authenticated"
    DATA_LOADED = "data_loaded"
    ANALYSIS_READY = "analysis_ready"


class UserRole(Enum):
    VIEWER = "viewer"
    ANALYST = "analyst"
    ADMIN = "admin"


# Complete tool catalog (not all exposed simultaneously)
TOOL_CATALOG = {
    "authenticate_user": {
        "name": "authenticate_user",
        "description": "Authenticate user with credentials to begin session. Required before any data operations.",
        "input_schema": {
            "type": "object",
            "properties": {
                "username": {"type": "string", "description": "User login name"},
                "password": {"type": "string", "description": "User password"}
            },
            "required": ["username", "password"]
        },
        "available_in_states": [WorkflowState.UNAUTHENTICATED],
        "required_role": UserRole.VIEWER
    },

    "load_dataset": {
        "name": "load_dataset",
        "description": "Load dataset from data warehouse for analysis. Requires authentication.",
        "input_schema": {
            "type": "object",
            "properties": {
                "dataset_id": {
                    "type": "string",
                    "description": "Dataset identifier from catalog"
                },
                "filters": {
                    "type": "object",
                    "description": "Optional filters to apply during load",
                    "properties": {
                        "date_range": {"type": "string",
                                       "description": "ISO date range, format: YYYY-MM-DD/YYYY-MM-DD"},
                        "category": {"type": "string", "description": "Category filter"}
                    }
                }
            },
            "required": ["dataset_id"]
        },
        "available_in_states": [WorkflowState.AUTHENTICATED],
        "required_role": UserRole.ANALYST
    },

    "run_statistical_analysis": {
        "name": "run_statistical_analysis",
        "description": "Perform statistical analysis on loaded dataset. Calculates correlations, distributions, and trends.",
        "input_schema": {
            "type": "object",
            "properties": {
                "analysis_type": {
                    "type": "string",
                    "enum": ["correlation", "distribution", "trend", "anomaly_detection"],
                    "description": "Type of statistical analysis to perform"
                },
                "variables": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of variable names from dataset to analyze"
                }
            },
            "required": ["analysis_type", "variables"]
        },
        "available_in_states": [WorkflowState.DATA_LOADED, WorkflowState.ANALYSIS_READY],
        "required_role": UserRole.ANALYST
    },

    "generate_visualization": {
        "name": "generate_visualization",
        "description": "Create data visualization from analysis results. Supports charts, graphs, and dashboards.",
        "input_schema": {
            "type": "object",
            "properties": {
                "viz_type": {
                    "type": "string",
                    "enum": ["line_chart", "bar_chart", "scatter_plot", "heatmap"],
                    "description": "Visualization type"
                },
                "data_source": {
                    "type": "string",
                    "description": "Reference to analysis result or dataset column"
                }
            },
            "required": ["viz_type", "data_source"]
        },
        "available_in_states": [WorkflowState.ANALYSIS_READY],
        "required_role": UserRole.ANALYST
    },

    "export_results": {
        "name": "export_results",
        "description": "Export analysis results to external format (CSV, PDF, Excel).",
        "input_schema": {
            "type": "object",
            "properties": {
                "format": {
                    "type": "string",
                    "enum": ["csv", "pdf", "excel"],
                    "description": "Export file format"
                },
                "include_visualizations": {
                    "type": "boolean",
                    "description": "Include generated charts in export"
                }
            },
            "required": ["format"]
        },
        "available_in_states": [WorkflowState.ANALYSIS_READY],
        "required_role": UserRole.ANALYST
    },

    "manage_user_permissions": {
        "name": "manage_user_permissions",
        "description": "Manage user roles and permissions. Admin only.",
        "input_schema": {
            "type": "object",
            "properties": {
                "target_user": {"type": "string", "description": "Username to modify"},
                "action": {
                    "type": "string",
                    "enum": ["grant_analyst", "revoke_analyst", "grant_admin"],
                    "description": "Permission change action"
                }
            },
            "required": ["target_user", "action"]
        },
        "available_in_states": [WorkflowState.AUTHENTICATED, WorkflowState.DATA_LOADED, WorkflowState.ANALYSIS_READY],
        "required_role": UserRole.ADMIN
    },

    "view_audit_log": {
        "name": "view_audit_log",
        "description": "View system audit log of all user actions. Admin only.",
        "input_schema": {
            "type": "object",
            "properties": {
                "time_range_hours": {
                    "type": "integer",
                    "description": "Number of hours of history to retrieve"
                }
            },
            "required": ["time_range_hours"]
        },
        "available_in_states": [WorkflowState.AUTHENTICATED, WorkflowState.DATA_LOADED, WorkflowState.ANALYSIS_READY],
        "required_role": UserRole.ADMIN
    }
}


class SessionManager:
    """Manages session state and dynamic tool provisioning"""

    def __init__(self, user_role: UserRole = UserRole.VIEWER):
        self.state = WorkflowState.UNAUTHENTICATED
        self.user_role = user_role
        self.loaded_dataset = None
        self.analysis_results = None
        self.authenticated_user = None

    def get_available_tools(self) -> List[Dict[str, Any]]:
        """
        Filter tool catalog based on current session state and user role
        Returns only tools applicable to current context
        """
        available_tools = []

        for tool_def in TOOL_CATALOG.values():
            # Check state availability
            if self.state not in tool_def["available_in_states"]:
                continue

            # Check role requirements
            if self.user_role.value == "viewer" and tool_def["required_role"] != UserRole.VIEWER:
                continue
            elif self.user_role.value == "analyst" and tool_def["required_role"] == UserRole.ADMIN:
                continue
            # Admin has access to everything

            # Add tool (without metadata fields)
            available_tools.append({
                "name": tool_def["name"],
                "description": tool_def["description"],
                "input_schema": tool_def["input_schema"]
            })

        return available_tools

    def get_system_prompt(self) -> str:
        """Generate context-aware system prompt"""
        base_prompt = f"""You are a data analysis assistant. Current session state: {self.state.value}
User role: {self.user_role.value}

"""

        if self.state == WorkflowState.UNAUTHENTICATED:
            return base_prompt + "User must authenticate before performing any operations. Guide them through authentication."

        elif self.state == WorkflowState.AUTHENTICATED:
            return base_prompt + f"User {self.authenticated_user} is authenticated. They can now load datasets for analysis."

        elif self.state == WorkflowState.DATA_LOADED:
            return base_prompt + f"Dataset '{self.loaded_dataset}' is loaded. User can run statistical analyses."

        elif self.state == WorkflowState.ANALYSIS_READY:
            return base_prompt + "Analysis complete. User can generate visualizations or export results."

        return base_prompt

    def execute_tool(self, tool_name: str, tool_input: dict) -> tuple[str, bool]:
        """Execute tool and update session state"""

        if tool_name == "authenticate_user":
            # Simulate authentication
            username = tool_input["username"]
            # In production: validate credentials
            self.authenticated_user = username
            self.state = WorkflowState.AUTHENTICATED

            return (json.dumps({
                "success": True,
                "message": f"User {username} authenticated successfully",
                "session_id": "sess-12345"
            }), False)

        elif tool_name == "load_dataset":
            if self.state != WorkflowState.AUTHENTICATED:
                return (json.dumps({
                    "success": False,
                    "errorCategory": "authentication",
                    "isRetryable": False,
                    "message": "Must authenticate before loading data"
                }), True)

            self.loaded_dataset = tool_input["dataset_id"]
            self.state = WorkflowState.DATA_LOADED

            return (json.dumps({
                "success": True,
                "dataset_id": self.loaded_dataset,
                "rows_loaded": 15420,
                "columns": ["date", "revenue", "category", "region"]
            }), False)

        elif tool_name == "run_statistical_analysis":
            if self.state not in [WorkflowState.DATA_LOADED, WorkflowState.ANALYSIS_READY]:
                return (json.dumps({
                    "success": False,
                    "errorCategory": "validation",
                    "isRetryable": False,
                    "message": "No dataset loaded for analysis"
                }), True)

            self.analysis_results = {
                "analysis_type": tool_input["analysis_type"],
                "variables": tool_input["variables"]
            }
            self.state = WorkflowState.ANALYSIS_READY

            return (json.dumps({
                "success": True,
                "analysis_type": tool_input["analysis_type"],
                "results": {
                    "correlation_coefficient": 0.87,
                    "p_value": 0.001,
                    "significant": True
                }
            }), False)

        elif tool_name == "generate_visualization":
            if self.state != WorkflowState.ANALYSIS_READY:
                return (json.dumps({
                    "success": False,
                    "errorCategory": "validation",
                    "isRetryable": False,
                    "message": "Must complete analysis before generating visualizations"
                }), True)

            return (json.dumps({
                "success": True,
                "visualization_id": "viz-789",
                "type": tool_input["viz_type"],
                "url": f"https://charts.example.com/viz-789.png"
            }), False)

        elif tool_name == "manage_user_permissions":
            if self.user_role != UserRole.ADMIN:
                return (json.dumps({
                    "success": False,
                    "errorCategory": "authentication",
                    "isRetryable": False,
                    "message": "Insufficient permissions. Admin role required."
                }), True)

            return (json.dumps({
                "success": True,
                "message": f"User {tool_input['target_user']} permissions updated",
                "action": tool_input["action"]
            }), False)

        return (json.dumps({
            "success": False,
            "errorCategory": "system",
            "isRetryable": False,
            "message": f"Unknown tool: {tool_name}"
        }), True)


def run_scoped_tool_demo():
    """Demonstrate dynamic tool provisioning through workflow"""

    print("=" * 80)
    print("DYNAMIC TOOL SCOPING DEMONSTRATION")
    print("=" * 80)

    # Scenario 1: Analyst user going through workflow
    session = SessionManager(user_role=UserRole.ANALYST)

    test_requests = [
        "I need to analyze sales data. Let me authenticate with username 'alice' and password 'secret123'",
        "Now load dataset 'sales_2024_q1' for me",
        "Run a correlation analysis on revenue and marketing_spend variables",
        "Create a scatter plot visualization of this correlation",
    ]

    for idx, user_request in enumerate(test_requests, 1):
        print(f"\n{'=' * 80}")
        print(f"REQUEST {idx}: {user_request}")
        print(f"{'=' * 80}")

        # Get tools available in current state
        available_tools = session.get_available_tools()
        system_prompt = session.get_system_prompt()

        print(f"\nSession State: {session.state.value}")
        print(f"User Role: {session.user_role.value}")
        print(f"Available Tools ({len(available_tools)}): {[t['name'] for t in available_tools]}\n")

        # Make request to Claude with scoped tools
        messages = [{"role": "user", "content": user_request}]

        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=2048,
            system=system_prompt,
            tools=available_tools,  # Only state-appropriate tools
            messages=messages
        )

        # Process tool calls
        if response.stop_reason == "tool_use":
            for block in response.content:
                if block.type == "tool_use":
                    print(f"Tool Called: {block.name}")
                    print(f"Input: {json.dumps(block.input, indent=2)}")

                    result, is_error = session.execute_tool(block.name, block.input)
                    print(f"Result: {result}")
                    print(f"New State: {session.state.value}\n")

    # Scenario 2: Viewer trying to access analyst tools
    print(f"\n{'=' * 80}")
    print("SCENARIO 2: Insufficient Permissions")
    print(f"{'=' * 80}\n")

    viewer_session = SessionManager(user_role=UserRole.VIEWER)
    viewer_session.state = WorkflowState.AUTHENTICATED  # Simulate authenticated viewer

    available_tools = viewer_session.get_available_tools()
    print(f"Viewer Role - Available Tools: {[t['name'] for t in available_tools]}")
    print("Notice: No analysis or management tools available to viewer role")


if __name__ == "__main__":
    run_scoped_tool_demo()