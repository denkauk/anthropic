# Context Isolation & Passing

**Domain:** 1.2–1.3  
**Questions:** Q21–Q40  

## Study Notes

Context isolation means each subagent receives only the context required for its task.

### Why it matters

- Reduces token usage
- Prevents context confusion
- Keeps agents inside their specialization
- Improves debugging and auditability

### Typical AgentContext

```python
@dataclass
class AgentContext:
    task_id: str
    task_description: str
    input_data: dict
    constraints: dict
    metadata: dict
```

### Production rule

Never pass full conversation history to every agent unless the full history is genuinely required.


## Exam Traps

- Passing full history “for completeness.”
- Ignoring quadratic token growth in long chains.
- Confusing context isolation with security isolation.


---

## Practice Questions

### Question 21
What is "context isolation" in multi-agent systems?

A) Preventing subagents from accessing the internet  
B) Ensuring each subagent receives only the information needed for its task  
C) Running subagents in separate containers  
D) Encrypting data passed between agents  

**Answer:** B

---

### Question 22
What problem does context isolation solve?

A) Security vulnerabilities  
B) Token bloat and context confusion  
C) Network latency  
D) Model hallucinations  

**Answer:** B

---

### Question 23
**[SCENARIO]** Subagent A generates 5,000 tokens of research. Subagent B needs to analyze this. Without proper context isolation, what happens?

A) Subagent B receives all 5,000 tokens, increasing cost and latency  
B) Subagent B cannot access the data  
C) The system automatically summarizes to 500 tokens  
D) Subagent B crashes due to context overflow  

**Answer:** A

---

### Question 24
What is "explicit context passing"?

A) Passing raw conversation histories between agents  
B) Using structured data objects to pass only necessary information  
C) Verbally explaining context in prompts  
D) Automatic context sharing via shared memory  

**Answer:** B

---

### Question 25
**[MULTIPLE SELECT]** An effective context isolation strategy includes:

A) Structured context objects (e.g., AgentContext dataclass)  
B) Each agent receives full conversation history  
C) Summary-based context compression  
D) Agents share database state  
E) Field-level access control in context objects  

**Answer:** A, C, E

---

### Question 26
What is "context leakage"?

A) Unauthorized access to user data  
B) When subagents receive information outside their task scope  
C) Memory leaks in the orchestration layer  
D) Data loss during agent transitions  

**Answer:** B

---

### Question 27
Why is context confusion problematic?

A) It increases latency  
B) Agents may respond to irrelevant information or perform out-of-scope tasks  
C) It causes API errors  
D) It prevents parallel execution  

**Answer:** B

---

### Question 28
**[SCENARIO]** Your system has 5 sequential agents. Without context isolation, each agent receives cumulative history. By agent 5, how does token count grow?

A) Linearly (O(n))  
B) Quadratically (O(n²))  
C) Exponentially (O(2ⁿ))  
D) Remains constant  

**Answer:** B

---

### Question 29
What should a properly isolated AgentContext include?

A) Full conversation history  
B) Only task description and relevant input data  
C) All previous agent outputs  
D) System-level configuration  

**Answer:** B

---

### Question 30
How do you pass results from Subagent A to Subagent B with proper isolation?

A) Give Subagent B full access to Subagent A's conversation  
B) Coordinator extracts relevant data from A's output and creates isolated context for B  
C) Subagents communicate directly  
D) Store in shared database that both access  

**Answer:** B

---

### Question 31
**[MULTIPLE SELECT]** Signs of poor context isolation include:

A) Token costs growing quadratically with agent chain length  
B) Subagents referencing information from other agents' tasks  
C) Decreased response latency  
D) Agents asking clarifying questions outside their scope  
E) Increased output quality  

**Answer:** A, B, D

---

### Question 32
What is the token efficiency gain of proper context isolation in a 3-agent sequential chain?

A) 10-20% reduction  
B) 30-50% reduction  
C) 50-70% reduction  
D) No significant difference  

**Answer:** C

---

### Question 33
**[SCENARIO]** A research agent receives context including the analysis agent's previous recommendations. What has gone wrong?

A) Forward context leakage (future info leaked to past)  
B) Backward context leakage (past info leaked to future)  
C) Correct design—agents should see all context  
D) Parallel execution error  

**Answer:** A

---

### Question 34
How should metadata be included in isolated contexts?

A) Include all system metadata  
B) Include only task-relevant metadata (agent type, task ID, timestamp)  
C) Never include metadata  
D) Metadata should be in a separate shared store  

**Answer:** B

---

### Question 35
What is "context summarization" in multi-agent systems?

A) The coordinator creates brief summaries of long subagent outputs  
B) Agents automatically compress their own contexts  
C) User requests are shortened  
D) Final outputs are summarized for users  

**Answer:** A

---

### Question 36
When should you use context summarization?

A) Always, for every agent transition  
B) When previous agent output is long but only key points are needed  
C) Never, it loses information  
D) Only for the final user-facing output  

**Answer:** B

---

### Question 37
**[SCENARIO]** Your context isolation implementation uses Python dataclasses. What's the primary benefit?

A) Better performance  
B) Type safety and enforced structure  
C) Automatic serialization  
D) Built-in compression  

**Answer:** B

---

### Question 38
How do you measure context isolation effectiveness?

A) Compare token usage with vs. without isolation  
B) Measure agent response accuracy  
C) Count the number of agents  
D) Monitor API latency  

**Answer:** A

---

### Question 39
**[MULTIPLE SELECT]** Best practices for context passing include:

A) Use structured data objects  
B) Include conversation metadata for debugging  
C) Pass entire conversation histories for completeness  
D) Validate context size before API calls  
E) Log context token estimates  

**Answer:** A, B, D, E

---

### Question 40
What is "context budget management"?

A) Limiting the total cost of API calls  
B) Monitoring and constraining token usage per context  
C) Budgeting for compute resources  
D) Limiting the number of agents  

**Answer:** B

---
