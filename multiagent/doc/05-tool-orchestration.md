# Tool-Based Orchestration

**Domain:** 1.2–1.3  
**Questions:** Q81–Q90  

## Study Notes

Tool-based orchestration uses structured tool calls to spawn or delegate work.

### Task tool pattern

A coordinator exposes a `Task` tool:

```json
{
  "agent_type": "research",
  "task_description": "...",
  "context": {...}
}
```

The orchestration layer receives the tool call and routes it to the correct subagent.

### Production rule

Tool schemas must be explicit, minimal, and validated.


## Exam Traps

- Thinking Claude directly executes spawned tasks.
- Omitting required fields from the Task tool schema.
- Forgetting tool results must be synthesized back into the coordinator flow.


---

## Practice Questions

### Question 81
What is "tool-based orchestration" in multi-agent systems?

A) Using command-line tools to manage agents  
B) The coordinator uses Claude's function calling to delegate tasks to subagents  
C) Subagents use external APIs  
D) Hardware-accelerated orchestration  

**Answer:** B

---

### Question 82
Why must 'Task' be in the coordinator's `allowedTools`?

A) For security compliance  
B) So Claude can invoke the Task tool to spawn subagents  
C) To enable parallel execution  
D) For logging purposes  

**Answer:** B

---

### Question 83
**[SCENARIO]** Your coordinator's Task tool schema includes `agent_type`, `task_description`, and `context`. What happens when Claude calls this tool?

A) Claude directly executes the task  
B) Your orchestration layer intercepts the call and routes to the appropriate subagent  
C) The task queues for later execution  
D) An error occurs  

**Answer:** B

---

### Question 84
What is the advantage of tool-based orchestration over direct agent calling?

A) Lower cost  
B) Claude naturally learns when to delegate vs. answer directly  
C) Faster execution  
D) No advantages  

**Answer:** B

---

### Question 85
**[MULTIPLE SELECT]** A well-designed Task tool schema should include:

A) `agent_type` (which specialist to use)  
B) `task_description` (what to do)  
C) `context` (relevant data)  
D) `api_key` (for authentication)  
E) `user_email` (for tracking)  

**Answer:** A, B, C

---

### Question 86
What should happen when the coordinator receives a Task tool call response?

A) Immediately return to user  
B) Process the result and potentially spawn additional tasks  
C) Discard and generate its own response  
D) Cache and end session  

**Answer:** B

---

### Question 87
Can a subagent spawned via Task tool itself use the Task tool?

A) No, only coordinators can use Task  
B) Yes, enabling hierarchical delegation  
C) Yes, but it creates infinite loops  
D) No, it violates context isolation  

**Answer:** B

---

### Question 88
**[SCENARIO]** Your coordinator calls Task tool, but the specified agent_type doesn't exist. What should your orchestration layer do?

A) Crash with error  
B) Return tool error response to coordinator for handling  
C) Silently ignore  
D) Use a random agent  

**Answer:** B

---

### Question 89
What is "tool response synthesis"?

A) Creating artificial tool responses  
B) The coordinator integrating tool results into ongoing reasoning  
C) Compressing tool outputs  
D) Validating tool schemas  

**Answer:** B

---

### Question 90
**[MULTIPLE SELECT]** Benefits of tool-based orchestration:

A) Declarative agent spawning  
B) Claude automatically determines when delegation is needed  
C) Structured communication patterns  
D) Eliminates need for coordinators  
E) Built-in retry logic  

**Answer:** A, B, C

---
