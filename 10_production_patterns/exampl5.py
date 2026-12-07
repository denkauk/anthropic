"""
Built-in Tools Simulation & Comparison
Demonstrates Edit vs Write, Grep efficiency, and tool selection strategy
"""

from dotenv import load_dotenv
import os
import json
import re
from typing import List, Dict, Any, Tuple
from anthropic import Anthropic

load_dotenv()
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# Simulated filesystem state
FILESYSTEM = {
    "config.json": json.dumps({
        "app_name": "ProductionApp",
        "version": "1.0.0",
        "database": {
            "host": "localhost",
            "port": 5432
        },
        "features": {
            "analytics": True,
            "beta_features": False
        }
    }, indent=2),

    "src/main.py": """#!/usr/bin/env python3
\"\"\"Main application entry point\"\"\"

import sys
from app.config import load_config
from app.database import Database

def main():
    # TODO: Add error handling
    config = load_config()
    db = Database(config['database'])

    # TODO: Implement health check
    print(f"Application {config['app_name']} started")

    # Main application loop
    run_server(db)

if __name__ == "__main__":
    main()
""",

    "src/utils.py": """\"\"\"Utility functions\"\"\"

def format_response(data, status_code=200):
    # TODO: Add response validation
    return {
        'status': status_code,
        'data': data
    }

def validate_input(user_input):
    # Security: validate all inputs
    if not isinstance(user_input, str):
        raise ValueError("Input must be string")
    return user_input.strip()
""",

    "tests/test_main.py": """import unittest
from src.main import main

class TestMain(unittest.TestCase):
    # TODO: Add more test cases
    def test_basic(self):
        pass
"""
}

# Track token consumption for comparison
token_usage = {
    "read": 0,
    "write": 0,
    "edit": 0,
    "grep": 0,
    "glob": 0
}


def estimate_tokens(text: str) -> int:
    """Rough token estimation (4 chars ≈ 1 token)"""
    return len(text) // 4


# Tool implementations

def tool_read(file_path: str) -> Tuple[str, bool]:
    """Read entire file contents"""
    if file_path not in FILESYSTEM:
        return json.dumps({
            "success": False,
            "errorCategory": "validation",
            "isRetryable": False,
            "message": f"File not found: {file_path}"
        }), True

    content = FILESYSTEM[file_path]
    token_usage["read"] += estimate_tokens(content)

    return json.dumps({
        "success": True,
        "file_path": file_path,
        "content": content,
        "lines": len(content.split('\n')),
        "size_bytes": len(content)
    }), False


def tool_write(file_path: str, content: str) -> Tuple[str, bool]:
    """Write entire file (replace or create)"""

    # Track token usage - entire content sent
    token_usage["write"] += estimate_tokens(content)

    # Simulate file write
    FILESYSTEM[file_path] = content

    return json.dumps({
        "success": True,
        "file_path": file_path,
        "operation": "created" if file_path not in FILESYSTEM else "replaced",
        "size_bytes": len(content),
        "warning": "Entire file replaced - previous content lost if existed"
    }), False


def tool_edit(file_path: str, changes: List[Dict[str, Any]]) -> Tuple[str, bool]:
    """
    Edit specific lines in file (diff-based)

    changes format:
    [
        {
            "start_line": 10,
            "end_line": 12,
            "new_content": "replacement text\\n"
        }
    ]
    """
    if file_path not in FILESYSTEM:
        return json.dumps({
            "success": False,
            "errorCategory": "validation",
            "isRetryable": False,
            "message": f"File not found: {file_path}. Use Write tool to create new files."
        }), True

    # Get current content
    lines = FILESYSTEM[file_path].split('\n')

    # Track token usage - only changed content sent
    total_change_tokens = 0
    for change in changes:
        total_change_tokens += estimate_tokens(change.get("new_content", ""))
    token_usage["edit"] += total_change_tokens

    # Apply changes (in reverse order to preserve line numbers)
    changes_applied = []
    for change in sorted(changes, key=lambda x: x["start_line"], reverse=True):
        start = change["start_line"] - 1  # Convert to 0-indexed
        end = change["end_line"]
        new_content = change["new_content"]

        # Store what changed for reporting
        old_content = '\n'.join(lines[start:end])
        changes_applied.append({
            "lines": f"{change['start_line']}-{change['end_line']}",
            "old": old_content,
            "new": new_content
        })

        # Apply edit
        new_lines = new_content.split('\n') if new_content else []
        lines[start:end] = new_lines

    # Update filesystem
    FILESYSTEM[file_path] = '\n'.join(lines)

    return json.dumps({
        "success": True,
        "file_path": file_path,
        "changes_applied": len(changes_applied),
        "diff": changes_applied,
        "token_efficiency": f"{total_change_tokens} tokens (vs {estimate_tokens(FILESYSTEM[file_path])} for full Write)"
    }), False


def tool_grep(pattern: str, file_pattern: str = "*") -> Tuple[str, bool]:
    """
    Search for pattern across files
    Returns only matching lines with context
    """
    import fnmatch

    matches = []
    total_content_size = 0

    for file_path, content in FILESYSTEM.items():
        # Check if file matches pattern
        if not fnmatch.fnmatch(file_path, file_pattern):
            continue

        total_content_size += len(content)

        # Search for pattern
        for line_num, line in enumerate(content.split('\n'), 1):
            if re.search(pattern, line):
                matches.append({
                    "file": file_path,
                    "line": line_num,
                    "content": line.strip()
                })

    # Token usage - only matching lines
    match_content = '\n'.join([m['content'] for m in matches])
    grep_tokens = estimate_tokens(match_content)
    token_usage["grep"] += grep_tokens

    # Compare to reading all files
    read_all_tokens = estimate_tokens('\n'.join(FILESYSTEM.values()))

    return json.dumps({
        "success": True,
        "pattern": pattern,
        "matches": matches,
        "match_count": len(matches),
        "files_searched": len([f for f in FILESYSTEM.keys() if fnmatch.fnmatch(f, file_pattern)]),
        "efficiency": f"{grep_tokens} tokens vs {read_all_tokens} if reading all files ({100 * (1 - grep_tokens / max(read_all_tokens, 1)):.1f}% savings)"
    }), False


def tool_glob(pattern: str) -> Tuple[str, bool]:
    """List files matching glob pattern"""
    import fnmatch

    matching_files = [
        {
            "path": path,
            "size": len(content),
            "lines": len(content.split('\n'))
        }
        for path, content in FILESYSTEM.items()
        if fnmatch.fnmatch(path, pattern)
    ]

    # Token usage - just file paths
    result_content = '\n'.join([f['path'] for f in matching_files])
    token_usage["glob"] += estimate_tokens(result_content)

    return json.dumps({
        "success": True,
        "pattern": pattern,
        "files": matching_files,
        "count": len(matching_files)
    }), False


# Tool definitions for Claude
tools = [
    {
        "name": "read_file",
        "description": "Read entire contents of a file. Use for: viewing complete files, understanding full context. AVOID for: searching specific content (use grep instead).",
        "input_schema": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Path to file to read"}
            },
            "required": ["file_path"]
        }
    },
    {
        "name": "write_file",
        "description": "Create new file or completely replace existing file. Use for: creating new files, generating small files. AVOID for: modifying existing files (use edit_file instead to preserve state and save tokens).",
        "input_schema": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Path to file"},
                "content": {"type": "string", "description": "Complete file content"}
            },
            "required": ["file_path", "content"]
        }
    },
    {
        "name": "edit_file",
        "description": "Edit specific lines in existing file using diff-based changes. PREFERRED over write_file for modifications. Preserves unchanged content and uses minimal tokens. Cannot create new files.",
        "input_schema": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Path to existing file"},
                "changes": {
                    "type": "array",
                    "description": "List of line-range changes to apply",
                    "items": {
                        "type": "object",
                        "properties": {
                            "start_line": {"type": "integer", "description": "First line to change (1-indexed)"},
                            "end_line": {"type": "integer", "description": "Last line to change (inclusive)"},
                            "new_content": {"type": "string", "description": "Replacement content for this range"}
                        },
                        "required": ["start_line", "end_line", "new_content"]
                    }
                }
            },
            "required": ["file_path", "changes"]
        }
    },
    {
        "name": "grep_files",
        "description": "Search for pattern across files. HIGHLY efficient - returns only matching lines. Use instead of reading files to search. Supports regex patterns.",
        "input_schema": {
            "type": "object",
            "properties": {
                "pattern": {"type": "string", "description": "Regex pattern to search for"},
                "file_pattern": {"type": "string",
                                 "description": "Glob pattern for files to search (default: all files)"}
            },
            "required": ["pattern"]
        }
    },
    {
        "name": "glob_files",
        "description": "List files matching glob pattern. Use to discover files before reading. Returns paths only (very token efficient).",
        "input_schema": {
            "type": "object",
            "properties": {
                "pattern": {"type": "string", "description": "Glob pattern (e.g., '*.py', 'src/**/*.js')"}
            },
            "required": ["pattern"]
        }
    }
]


def execute_tool(tool_name: str, tool_input: Dict[str, Any]) -> Tuple[str, bool]:
    """Route tool execution"""
    if tool_name == "read_file":
        return tool_read(tool_input["file_path"])
    elif tool_name == "write_file":
        return tool_write(tool_input["file_path"], tool_input["content"])
    elif tool_name == "edit_file":
        return tool_edit(tool_input["file_path"], tool_input["changes"])
    elif tool_name == "grep_files":
        return tool_grep(tool_input["pattern"], tool_input.get("file_pattern", "*"))
    elif tool_name == "glob_files":
        return tool_glob(tool_input["pattern"])

    return json.dumps({"success": False, "error": "Unknown tool"}), True


def run_tool_comparison_demo():
    """Demonstrate tool selection and efficiency"""

    print("=" * 80)
    print("BUILT-IN TOOLS COMPARISON & EFFICIENCY DEMONSTRATION")
    print("=" * 80)
    print()

    # Scenario 1: Inefficient approach (Read then manually search)
    print("SCENARIO 1: Finding TODO comments")
    print("=" * 80)

    user_request = "Find all TODO comments in Python files and list what needs to be done"

    print(f"Task: {user_request}\n")

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=4096,
        tools=tools,
        messages=[{"role": "user", "content": user_request}]
    )

    # Process agentic loop
    messages = [{"role": "user", "content": user_request}]
    iteration = 0

    while response.stop_reason == "tool_use" and iteration < 5:
        iteration += 1

        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                print(f"[Iteration {iteration}] Tool: {block.name}")
                print(f"Input: {json.dumps(block.input, indent=2)}")

                result, is_error = execute_tool(block.name, block.input)
                print(f"Result preview: {result[:200]}...\n")

                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result,
                    "is_error": is_error
                })

        messages.append({"role": "assistant", "content": response.content})
        messages.append({"role": "user", "content": tool_results})

        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=4096,
            tools=tools,
            messages=messages
        )

    # Extract final response
    final_text = next(
        (block.text for block in response.content if hasattr(block, "text")),
        "No response"
    )

    print("Final Response:")
    print(final_text)
    print()

    # Scenario 2: Efficient file editing
    print("\n" + "=" * 80)
    print("SCENARIO 2: Updating configuration (Edit vs Write)")
    print("=" * 80)
    print()

    # Reset token counters for fair comparison
    write_tokens_before = token_usage["write"]
    edit_tokens_before = token_usage["edit"]

    user_request_edit = "In config.json, change the database port from 5432 to 5433 and enable beta_features"

    print(f"Task: {user_request_edit}\n")

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=4096,
        tools=tools,
        messages=[{"role": "user", "content": user_request_edit}]
    )

    messages = [{"role": "user", "content": user_request_edit}]

    while response.stop_reason == "tool_use":
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                print(f"Tool: {block.name}")
                print(f"Input: {json.dumps(block.input, indent=2)}")

                result, is_error = execute_tool(block.name, block.input)
                print(f"Result: {result}\n")

                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result,
                    "is_error": is_error
                })

        messages.append({"role": "assistant", "content": response.content})
        messages.append({"role": "user", "content": tool_results})

        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=4096,
            tools=tools,
            messages=messages
        )

    # Print efficiency summary
    print("\n" + "=" * 80)
    print("TOKEN EFFICIENCY ANALYSIS")
    print("=" * 80)
    print()
    print(f"Read operations:  {token_usage['read']:,} tokens")
    print(f"Write operations: {token_usage['write']:,} tokens")
    print(f"Edit operations:  {token_usage['edit']:,} tokens")
    print(f"Grep operations:  {token_usage['grep']:,} tokens")
    print(f"Glob operations:  {token_usage['glob']:,} tokens")
    print()
    print("Key Insights:")
    print("• Grep vs Read-all for search: ~95% token savings")
    print("• Edit vs Write for modifications: ~90% token savings (for large files)")
    print("• Glob before Read: Prevents reading unnecessary files")
    print()
    print("Best Practices:")
    print("✓ Use grep_files for pattern searches")
    print("✓ Use edit_file for modifying existing files")
    print("✓ Use glob_files to discover relevant files first")
    print("✓ Use write_file only for new files or complete replacements")
    print("✓ Reserve read_file for when full content is genuinely needed")


if __name__ == "__main__":
    run_tool_comparison_demo()