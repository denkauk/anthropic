"""
Example: orchestrator delegates a task to a subagent. The subagent runs its
own tool-use loop, and MUST call report_completion as its final action so the
orchestrator can programmatically detect that the task is finished.

Pattern:
  1. Give the subagent its working tools (e.g. read_file, run_tests) PLUS
     a report_completion tool.
  2. Run the subagent's own agentic loop.
  3. When the subagent calls report_completion, stop the loop and hand the
     structured result back to the orchestrator instead of raw text.
"""

import json
import anthropic

client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env

MODEL = "claude-sonnet-4-6"

# ---------------------------------------------------------------------------
# 1. Tool definitions available to the subagent
# ---------------------------------------------------------------------------

WORKING_TOOLS = [
    {
        "name": "read_file",
        "description": "Read the contents of a file in the repo.",
        "input_schema": {
            "type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"],
        },
    },
    {
        "name": "run_tests",
        "description": "Run the test suite and return pass/fail output.",
        "input_schema": {"type": "object", "properties": {}},
    },
]

REPORT_COMPLETION_TOOL = {
    "name": "report_completion",
    "description": (
        "Call this exactly once, as your final action, when the delegated "
        "task is fully finished or you have determined you cannot finish it. "
        "Do not call any other tools after this."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "status": {
                "type": "string",
                "enum": ["success", "failure", "partial"],
            },
            "summary": {"type": "string"},
            "files_changed": {
                "type": "array",
                "items": {"type": "string"},
            },
            "criteria_met": {
                "type": "object",
                "properties": {
                    "no_breaking_api_changes": {"type": "boolean"},
                    "all_tests_pass": {"type": "boolean"},
                },
                "required": ["no_breaking_api_changes", "all_tests_pass"],
            },
            "blockers": {"type": ["string", "null"]},
        },
        "required": ["status", "summary", "criteria_met"],
    },
}

ALL_TOOLS = WORKING_TOOLS + [REPORT_COMPLETION_TOOL]


# ---------------------------------------------------------------------------
# 2. Stub implementations of the "working" tools (replace with real logic)
# ---------------------------------------------------------------------------

def execute_working_tool(name: str, tool_input: dict) -> str:
    if name == "read_file":
        return f"# stub contents of {tool_input['path']}\nclass OrderService {{ ... }}"
    if name == "run_tests":
        return "12 passed, 0 failed"
    raise ValueError(f"Unknown tool: {name}")


# ---------------------------------------------------------------------------
# 3. The subagent loop
# ---------------------------------------------------------------------------

def run_subagent(task_prompt: str) -> dict:
    """
    Runs the subagent's own tool-use loop until it calls report_completion.
    Returns the structured completion payload (a dict) to the orchestrator.
    """
    system_prompt = (
        "You are a refactoring specialist subagent. Use the working tools "
        "to accomplish the task. When you have fully completed the task — "
        "or determined you cannot — call report_completion as your final "
        "action. This is mandatory; the orchestrator will not know you are "
        "done otherwise. Do not end with plain text."
    )

    messages = [{"role": "user", "content": task_prompt}]

    while True:
        response = client.messages.create(
            model=MODEL,
            max_tokens=2048,
            system=system_prompt,
            tools=ALL_TOOLS,
            messages=messages,
        )

        messages.append({"role": "assistant", "content": response.content})

        # Check whether the subagent called report_completion this turn
        completion_call = next(
            (b for b in response.content
             if b.type == "tool_use" and b.name == "report_completion"),
            None,
        )
        if completion_call is not None:
            # Loop ends here — this IS the signal the orchestrator waits for.
            return completion_call.input  # structured dict, not raw text

        if response.stop_reason != "tool_use":
            # Model stopped without calling report_completion — treat as a
            # protocol violation rather than silently guessing "done".
            raise RuntimeError(
                "Subagent stopped without calling report_completion. "
                f"stop_reason={response.stop_reason}"
            )

        # Otherwise, execute whatever working tools were called and continue
        # the loop.
        tool_results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            if block.name == "report_completion":
                continue  # handled above
            result_text = execute_working_tool(block.name, block.input)
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": result_text,
            })

        messages.append({"role": "user", "content": tool_results})


# ---------------------------------------------------------------------------
# 4. Orchestrator side: delegate, then act on the structured result
# ---------------------------------------------------------------------------

def orchestrator():
    task = (
        "Extract the payment logic out of OrderService.java into a new "
        "PaymentService.java. Success criteria: no breaking API changes, "
        "all tests must still pass."
    )

    result = run_subagent(task)

    print(json.dumps(result, indent=2))

    # Orchestrator branches on structured fields, not on parsing prose.
    if result["status"] == "success" and result["criteria_met"]["all_tests_pass"]:
        print("-> Orchestrator: merging subagent's work.")
    elif result["status"] == "partial":
        print("-> Orchestrator: escalating remaining work to a human or retry.")
    else:
        print(f"-> Orchestrator: task failed. Blockers: {result.get('blockers')}")


if __name__ == "__main__":
    orchestrator()
