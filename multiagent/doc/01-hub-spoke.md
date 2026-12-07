# Hub-and-Spoke Architecture

**Domain:** 1.2–1.3  
**Questions:** Q1–Q20  

## Study Notes

Hub-and-Spoke is a centralized multi-agent architecture. The Coordinator is the hub; specialist agents are spokes.

### Coordinator does

- Decomposes complex user requests
- Routes tasks to the correct subagent
- Tracks dependencies and execution state
- Handles retries, fallbacks, and synthesis
- Maintains observability and accountability

### Coordinator should not do

- Domain-specific research
- Detailed analysis that belongs to a specialist
- Writing or coding unless that is explicitly its role

### Production rule

The hub owns orchestration. Spokes own specialized execution.


## Exam Traps

- Thinking the coordinator should perform the specialist work.
- Assuming hub-and-spoke means agents can talk directly.
- Forgetting the coordinator can be code, an LLM, or a hybrid orchestration layer.


---

## Practice Questions

### Question 1
What is the primary role of the Coordinator (Hub) in a hub-and-spoke architecture?

A) Execute domain-specific tasks like data analysis  
B) Decompose tasks, route to subagents, and synthesize results  
C) Store conversation history for all subagents  
D) Provide backup functionality when subagents fail  

**Answer:** B

---

### Question 2
Which of the following is NOT a responsibility of the Coordinator agent?

A) Task decomposition  
B) Result synthesis  
C) Performing specialized research  
D) Managing execution flow  

**Answer:** C

---

### Question 3
In a hub-and-spoke architecture with 5 subagents, how many direct communication paths exist?

A) 5 (Hub ↔ each spoke)  
B) 10 (bidirectional between all agents)  
C) 20 (full mesh)  
D) 25 (all possible combinations)  

**Answer:** A

---

### Question 4
What is the main advantage of hub-and-spoke over mesh architecture?

A) Higher throughput for parallel tasks  
B) Reduced coordination complexity and clear accountability  
C) Better fault tolerance  
D) Lower total token usage  

**Answer:** B

---

### Question 5
**[SCENARIO]** Your coordinator receives a request requiring 8 different specialized analyses. The coordinator decomposes this into 8 separate subagent calls. What architectural problem does this indicate?

A) Insufficient subagent specialization  
B) Over-decomposition leading to excessive coordination overhead  
C) Lack of parallel execution capability  
D) Inadequate error handling  

**Answer:** B

---

### Question 6
Which statement about subagent communication in hub-and-spoke is TRUE?

A) Subagents can communicate directly with each other  
B) All subagent communication must pass through the hub  
C) Subagents share a common memory pool  
D) Subagents automatically synchronize their contexts  

**Answer:** B

---

### Question 7
**[MULTIPLE SELECT]** Select all valid reasons to use a hub-and-spoke architecture:

A) Need centralized coordination and control  
B) Tasks require clear sequencing and dependencies  
C) Need peer-to-peer agent negotiation  
D) Want simplified debugging and observability  
E) Require autonomous agent decision-making  

**Answer:** A, B, D

---

### Question 8
What happens if a subagent in hub-and-spoke architecture fails?

A) All other subagents automatically fail  
B) The hub can retry or route to an alternative subagent  
C) The entire system must restart  
D) Adjacent subagents take over the failed task  

**Answer:** B

---

### Question 9
In hub-and-spoke, the "hub" should be implemented as:

A) The most powerful LLM available  
B) An orchestration layer that may or may not use an LLM  
C) Always a rule-based system without AI  
D) A distributed consensus algorithm  

**Answer:** B

---

### Question 10
**[SCENARIO]** Your coordinator is taking 15 seconds per request just for task decomposition. What optimization should you consider?

A) Switch to mesh architecture  
B) Cache common decomposition patterns or use smaller models  
C) Eliminate the coordinator entirely  
D) Increase max_tokens for the coordinator  

**Answer:** B

---

### Question 11
What is "coordinator bloat"?

A) When the coordinator stores too much conversation history  
B) When the coordinator performs domain-specific work instead of just orchestration  
C) When the coordinator uses too many tokens per call  
D) When the coordinator manages too many subagents  

**Answer:** B

---

### Question 12
How should you handle a situation where a subagent returns an error?

A) Immediately return the error to the user  
B) Retry automatically without limit  
C) Have the coordinator implement retry logic with fallback strategies  
D) Ignore the error and synthesize from remaining results  

**Answer:** C

---

### Question 13
**[MULTIPLE SELECT]** Which metrics are most important for monitoring a hub-and-spoke system?

A) Coordinator call latency  
B) Subagent success rates  
C) Inter-agent message size  
D) Context token counts per agent  
E) Total system throughput  

**Answer:** A, B, D, E

---

### Question 14
In a well-designed hub-and-spoke system, what percentage of total tokens should the coordinator typically consume?

A) 50-60% (most of the work)  
B) 20-30% (orchestration overhead)  
C) 5-10% (minimal coordination)  
D) 70-80% (synthesis is expensive)  

**Answer:** C

---

### Question 15
What is the best practice for coordinator synthesis prompts?

A) Include full subagent conversation histories  
B) Include only subagent outputs and the original request  
C) Let the coordinator recreate analysis from scratch  
D) Include all intermediate reasoning steps  

**Answer:** B

---

### Question 16
**[SCENARIO]** You have 3 subagents: Research, Analysis, Writing. The user requests a report. What is the correct orchestration flow?

A) Parallel: All three agents work simultaneously  
B) Sequential: Research → Analysis → Writing  
C) Mesh: Agents coordinate peer-to-peer  
D) Circular: Writing → Research → Analysis → Writing  

**Answer:** B

---

### Question 17
When should a coordinator spawn a new subagent vs. reusing an existing one?

A) Always spawn new subagents for context isolation  
B) Always reuse subagents to save initialization overhead  
C) Spawn new when context should be isolated; reuse for continuation  
D) It doesn't matter, they're stateless  

**Answer:** C

---

### Question 18
What is the "single point of failure" concern in hub-and-spoke?

A) If any subagent fails, the system fails  
B) If the coordinator fails, the system cannot function  
C) If the database fails, agents lose context  
D) If the API rate limit is hit, all agents stop  

**Answer:** B

---

### Question 19
How do you mitigate the single point of failure in hub-and-spoke?

A) Use redundant coordinators with failover  
B) Switch to mesh architecture  
C) Eliminate the coordinator  
D) It cannot be mitigated  

**Answer:** A

---

### Question 20
**[SCENARIO]** Your coordinator is spending 40% of its tokens re-explaining the same system context to subagents. What pattern should you implement?

A) Pre-baked system prompts for each subagent type  
B) Larger context windows  
C) Context compression  
D) Eliminate system context entirely  

**Answer:** A

---
