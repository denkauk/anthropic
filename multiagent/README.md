Assistant

# Week 2 Study Guide: Multi-Agent Orchestration (Domains 1.2–1.3)

## Claude Certified Architect Foundations


---


# PART 1: THEORETICAL FOUNDATIONS


## 1. Hub-and-Spoke Architecture


### Framework Definition


The **Hub-and-Spoke Architecture** is a centralized orchestration pattern where:


- **Hub (Coordinator)**: A single agent that receives requests, decomposes tasks, routes work to specialists, and aggregates results

- **Spokes (Subagents)**: Specialized agents that execute specific subtasks independently


```

                    ┌─────────────┐

                    │ Coordinator │ ◄── User Request

                    │    (Hub)    │

                    └──────┬──────┘

                           │

              ┌────────────┼────────────┐

              │            │            │

        ┌─────▼─────┐ ┌───▼────┐ ┌────▼─────┐

        │ Subagent  │ │Subagent│ │ Subagent │

        │     1     │ │   2    │ │    3     │

        │ (Spoke)   │ │(Spoke) │ │ (Spoke)  │

        └───────────┘ └────────┘ └──────────┘

```


### Coordinator Role


The Coordinator is responsible for:


1. **Task Decomposition**: Breaking complex queries into manageable subtasks

2. **Routing Logic**: Determining which subagent handles which task

3. **Context Management**: Creating isolated contexts for each subagent

4. **Result Synthesis**: Aggregating outputs into a coherent final response

5. **Error Handling**: Managing failures and retries


**Critical Best Practice**: The Coordinator should NOT perform domain-specific work—only orchestration.


### Subagent Context Isolation


**Context isolation** means each subagent receives ONLY the information necessary for its specific task. This prevents:


#### Token Bloat

- Without isolation, subagents receive entire conversation histories

- Each API call includes unnecessary context → wasted tokens

- Cost scales exponentially with multiple agents


**Example**: If Subagent 1 generates 2000 tokens, and Subagent 2 needs that output, isolation means Subagent 2 gets only the relevant summary (200 tokens), not the full 2000.


#### Context Confusion

- Full history exposure causes subagents to respond to irrelevant information

- Agents may attempt tasks outside their specialization

- Output quality degrades due to attention dilution


**Implementation Pattern**:

```python

# ❌ BAD: No isolation

subagent_context = entire_conversation_history


# ✅ GOOD: Explicit isolation

subagent_context = {

    "task": "specific_instruction",

    "relevant_data": filtered_previous_results,

    "constraints": task_specific_rules

}

```


---


## 2. Subagent Spawning via Task Tool


### The Task Tool Pattern


In **tool-based orchestration**, the Coordinator uses Claude's function calling capability with a dedicated `Task` tool to spawn subagents dynamically.


### Why 'Task' Must Be in allowedTools


```python

tools = [

    {

        "name": "Task",

        "description": "Delegate a subtask to a specialized subagent",

        "input_schema": {

            "type": "object",

            "properties": {

                "agent_type": {"type": "string", "enum": ["research", "analysis", "code"]},

                "task_description": {"type": "string"},

                "context": {"type": "object"}

            },

            "required": ["agent_type", "task_description"]

        }

    }

]

```


**Key Concepts**:


1. **Declarative Spawning**: The Coordinator doesn't directly instantiate subagents—it declares intent via tool calls

2. **Dynamic Routing**: Based on `agent_type`, your orchestration layer routes to the appropriate subagent

3. **Structured Communication**: The tool schema enforces consistent context passing


### Flow Example


```

Coordinator receives query

    ↓

Coordinator calls Tool: Task(agent_type="research", task="X", context={...})

    ↓

Orchestration layer intercepts tool call

    ↓

Spawns ResearchAgent with provided context

    ↓

ResearchAgent returns result

    ↓

Result passed back to Coordinator as tool response

    ↓

Coordinator synthesizes and continues or spawns next agent

```


**Claude Advantage**: Using Claude's native tool calling ensures the model naturally learns when to delegate vs. when to answer directly.


---


## 3. Parallel Execution & Session Forking


### Parallel Subagent Execution


When subtasks are **independent**, execute subagents concurrently to reduce latency:


```python

# Sequential: 5s + 5s = 10s total

result1 = research_agent.execute(task1)

result2 = analysis_agent.execute(task2)


# Parallel: max(5s, 5s) = 5s total

import asyncio

results = await asyncio.gather(

    research_agent.execute_async(task1),

    analysis_agent.execute_async(task2)

)

```


**When to Use Parallel Execution**:

- ✅ Tasks are independent (no data dependencies)

- ✅ Latency reduction is critical

- ✅ Rate limits allow concurrent requests


**When to Avoid**:

- ❌ Task 2 depends on Task 1's output (use sequential)

- ❌ Shared state requires synchronization

- ❌ API rate limits would cause throttling


### Session Forking (fork_session)


**Session forking** creates branched conversation contexts for exploratory workflows:


```python

# Main session

main_session = ["Initial context", "User query"]


# Fork for parallel exploration

branch_a = fork_session(main_session)  # Explores option A

branch_b = fork_session(main_session)  # Explores option B


# Each branch maintains main context but diverges independently

branch_a.add("Exploring aggressive strategy...")

branch_b.add("Exploring conservative strategy...")


# Later: merge insights

final_result = coordinator.synthesize([branch_a.result, branch_b.result])

```


**Use Cases**:

- **Scenario Analysis**: Compare different approaches simultaneously

- **Multi-Perspective Reasoning**: Get specialist views on the same problem

- **Draft Variations**: Generate multiple versions for A/B testing


**Implementation Pattern**:

```python

def fork_session(base_messages: List[Dict]) -> List[Dict]:

    """Creates a deep copy of conversation state for independent branching"""

    return copy.deepcopy(base_messages)

```


**Critical Consideration**: Each fork is a separate API call—monitor costs for deep fork trees.


---


## 4. Task Decomposition Pitfalls


### "Overly Narrow = Coverage Gaps"


**The Problem**: When the Coordinator decomposes tasks too granularly, it may:

1. Miss connections between related subtasks

2. Create artificial boundaries that fragment holistic understanding

3. Generate redundant API calls for overlapping work


### Example Scenario


**User Query**: "Analyze our Q4 sales performance and provide strategic recommendations"


#### ❌ Overly Narrow Decomposition

```

Task 1: "Calculate total Q4 revenue"

Task 2: "Calculate Q3 revenue" 

Task 3: "Compute revenue delta"

Task 4: "List top 3 products"

Task 5: "List bottom 3 products"

Task 6: "Suggest strategy for top products"

Task 7: "Suggest strategy for bottom products"

```


**Problems**:

- 7 sequential API calls when 2-3 would suffice

- Agents can't see relationships (e.g., Q4 spike in Product X correlates with marketing campaign)

- Coordinator must do heavy synthesis work without domain context


#### ✅ Optimal Decomposition

```

Task 1 (Research Agent): "Analyze Q4 sales data comprehensively: 

    - Compare to Q3 and Q4 prior year

    - Identify top/bottom performers with context

    - Note any anomalies or trends"

    

Task 2 (Strategy Agent): "Based on sales analysis, develop strategic recommendations:

    - Leverage high performers

    - Address underperformers

    - Consider market trends"

```


**Benefits**:

- Agents have sufficient context to provide nuanced insights

- Natural information flow between agents

- Reduced coordination overhead


### Best Practices for Task Decomposition


1. **Goldilocks Principle**: Not too narrow (fragmentation), not too broad (loss of specialization)


2. **Dependency Mapping**: 

   ```python

   # Visualize task dependencies

   Task A (no dependencies) ──┐

   Task B (no dependencies) ──┼──> Task D (depends on A, B, C)

   Task C (no dependencies) ──┘

   ```


3. **Context Sufficiency Test**: Ask "Can this subagent answer meaningfully with only this context?"


4. **Iterative Refinement**: Start broader, then subdivide only if:

   - A single agent times out

   - The task requires conflicting expertise

   - You need parallel execution for latency


### Anti-Pattern Detection


```python

# RED FLAG: Too many sequential tasks

if len(task_queue) > 5 and all_tasks_sequential:

    logger.warning("Potential over-decomposition detected")


# RED FLAG: Tasks sharing >70% context overlap

if context_similarity(task1, task2) > 0.7:

    logger.warning("Consider merging tasks")

```


---


# PART 2: PRACTICAL IMPLEMENTATION


## Production-Ready Multi-Agent Orchestration System


```python

"""

Multi-Agent Orchestration System - Production Implementation

Demonstrates: Hub-and-Spoke, Context Isolation, Parallel Execution, Optimal Task Decomposition


Architecture:

    Coordinator (Hub) ──┬──> Research Agent (Spoke 1) - Data gathering

                        └──> Strategy Agent (Spoke 2) - Analysis & recommendations


Context Flow: Explicit isolation via AgentContext dataclass

Execution: Supports both sequential and parallel modes

"""