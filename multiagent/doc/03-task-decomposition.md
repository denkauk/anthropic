# Task Decomposition

**Domain:** 1.2–1.3  
**Questions:** Q41–Q60  

## Study Notes

Task decomposition splits a complex request into meaningful subtasks.

### Good decomposition

- 2–4 substantial tasks
- Clear boundaries
- Minimal overlap
- Simple dependency graph
- Each task has sufficient context

### Bad decomposition

- Too many tiny tasks
- Missing analysis stage
- Tasks with unclear owner
- Tasks that require the same context and should be merged

### Production rule

Decompose by expertise and dependency, not by every tiny operation.


## Exam Traps

- Over-decomposing into many tiny tasks.
- Creating research tasks without an analysis task.
- Forgetting dependencies determine sequential vs. parallel execution.


---

## Practice Questions

### Question 41
What is task decomposition in multi-agent systems?

A) Breaking down the coordinator into smaller agents  
B) Splitting complex user requests into specialized subtasks  
C) Decomposing code into functions  
D) Breaking API responses into chunks  

**Answer:** B

---

### Question 42
What does "overly narrow task decomposition" mean?

A) Tasks are too simple  
B) Tasks are split too granularly, causing coordination overhead and coverage gaps  
C) Tasks are too specific to certain domains  
D) Not enough agents are used  

**Answer:** B

---

### Question 43
**[SCENARIO]** User asks: "Analyze Q4 sales." You decompose into: "Get Q4 revenue", "Get Q3 revenue", "Calculate delta", "Get product list", "Rank products". What's wrong?

A) Not enough tasks  
B) Tasks are too broad  
C) Over-decomposition—should be 2-3 broader analytical tasks  
D) Missing error handling tasks  

**Answer:** C

---

### Question 44
What is the "Goldilocks principle" of task decomposition?

A) Tasks should be extremely detailed  
B) Tasks should be as broad as possible  
C) Tasks should be neither too narrow nor too broad  
D) Only use 3 tasks maximum  

**Answer:** C

---

### Question 45
**[MULTIPLE SELECT]** Signs of good task decomposition:

A) Each task requires genuine specialist expertise  
B) 10+ tasks for comprehensive coverage  
C) Tasks have clear boundaries but sufficient context  
D) Most tasks can run in parallel  
E) Task dependencies form a simple DAG  

**Answer:** A, C, E

---

### Question 46
How many tasks should most user requests decompose into?

A) 1-2 tasks  
B) 2-4 tasks  
C) 5-10 tasks  
D) 10+ tasks for thoroughness  

**Answer:** B

---

### Question 47
What is a "coverage gap" in task decomposition?

A) When no agent is available for a task  
B) When important aspects of the request aren't addressed by any subtask  
C) When tasks overlap too much  
D) When agents don't have enough context  

**Answer:** B

---

### Question 48
**[SCENARIO]** You decompose "Analyze competitor pricing" into "Get competitor A price", "Get competitor B price", "Get our price". What's missing?

A) Nothing, this is complete  
B) Analysis task—data gathering without insight generation  
C) More competitors  
D) Historical price data  

**Answer:** B

---

### Question 49
When should you decompose into sequential vs. parallel tasks?

A) Always use parallel for speed  
B) Sequential when tasks have dependencies; parallel when independent  
C) Always sequential for reliability  
D) Based on agent availability  

**Answer:** B

---

### Question 50
What is a "task dependency graph"?

A) Code dependency visualization  
B) Visual representation of which tasks depend on others' outputs  
C) Agent communication diagram  
D) API call sequence  

**Answer:** B

---

### Question 51
**[MULTIPLE SELECT]** Red flags indicating over-decomposition:

A) More than 5 sequential tasks  
B) Tasks share >70% context overlap  
C) Coordinator synthesis becomes complex  
D) All tasks can run in parallel  
E) Each task completes in <30 tokens  

**Answer:** A, B, C, E

---

### Question 52
How should the coordinator perform task decomposition?

A) Use hardcoded rules  
B) Use Claude to intelligently analyze and decompose requests  
C) Always use the same 3-task template  
D) Ask the user to decompose their request  

**Answer:** B

---

### Question 53
What is "context sufficiency testing" for task decomposition?

A) Verifying API context limits  
B) Asking "Can this subagent answer meaningfully with only this context?"  
C) Testing network bandwidth  
D) Validating user input completeness  

**Answer:** B

---

### Question 54
**[SCENARIO]** Your decomposition creates: Task A (research) and Task B (analysis based on A). What execution strategy is required?

A) Parallel  
B) Sequential  
C) Mesh  
D) Circular  

**Answer:** B

---

### Question 55
When should you iteratively refine task decomposition?

A) Never, stick with initial decomposition  
B) When a single task times out, requires conflicting expertise, or needs parallel execution  
C) After every user request  
D) Only when errors occur  

**Answer:** B

---

### Question 56
What is "task granularity"?

A) How detailed or broad each decomposed task is  
B) The number of agents available  
C) API token precision  
D) Output format detail level  

**Answer:** A

---

### Question 57
**[MULTIPLE SELECT]** Factors affecting optimal task granularity:

A) Complexity of user request  
B) Available agent specializations  
C) Latency requirements  
D) Current time of day  
E) Budget constraints  

**Answer:** A, B, C, E

---

### Question 58
What should you do when decomposition creates tasks requiring conflicting expertise?

A) Create a hybrid agent  
B) Split into separate agents with appropriate expertise  
C) Choose one expertise and compromise  
D) Escalate to human expert  

**Answer:** B

---

### Question 59
**[SCENARIO]** Your decomposition yields: "Research current market" and "Research historical trends". Both go to the same research agent. Should you merge these tasks?

A) Yes, they're both research and should be one task  
B) No, temporal focus differs significantly  
C) Yes, always minimize task count  
D) No, more tasks = better quality  

**Answer:** A (or B could be justified—this tests nuanced thinking)

---

### Question 60
What is the relationship between task decomposition and context isolation?

A) No relationship  
B) Good decomposition enables cleaner context isolation  
C) Context isolation prevents good decomposition  
D) They are mutually exclusive  

**Answer:** B

---
