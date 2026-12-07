# Parallel Execution & Session Forking

**Domain:** 1.2–1.3  
**Questions:** Q61–Q80  

## Study Notes

Parallel execution reduces latency when tasks are independent. Session forking explores multiple variations of the same context.

### Parallel execution

Use when tasks have no dependencies.

```python
results = await asyncio.gather(*tasks, return_exceptions=True)
```

### Session forking

Use when you need multiple perspectives or scenarios from the same starting state.

### Production rule

Parallelism improves latency, not token cost. Every branch still costs tokens.


## Exam Traps

- Assuming parallel execution always improves everything.
- Forgetting rate limits and timeout handling.
- Confusing parallel execution with session forking.


---

## Practice Questions

### Question 61
What is parallel execution in multi-agent systems?

A) Running multiple agents on different servers  
B) Executing independent subtasks concurrently to reduce latency  
C) Using multiple API keys  
D) Multi-threading within a single agent  

**Answer:** B

---

### Question 62
**[SCENARIO]** You have 3 independent tasks, each taking 5 seconds. What is the latency improvement with parallel execution?

A) No improvement  
B) 5 seconds (from 15s to 10s)  
C) 10 seconds (from 15s to 5s)  
D) 15 seconds (from 15s to 0s)  

**Answer:** C

---

### Question 63
When should you NOT use parallel execution?

A) When tasks are independent  
B) When Task B depends on Task A's output  
C) When latency is critical  
D) When cost is a concern  

**Answer:** B

---

### Question 64
What Python construct enables parallel agent execution?

A) `threading.Thread`  
B) `multiprocessing.Pool`  
C) `asyncio.gather()`  
D) `concurrent.futures`  

**Answer:** C (most common for async API calls)

---

### Question 65
**[MULTIPLE SELECT]** Requirements for safe parallel execution:

A) Tasks must be independent  
B) No shared mutable state  
C) Same agent type for all tasks  
D) API rate limits allow concurrent requests  
E) All tasks must complete in same time  

**Answer:** A, B, D

---

### Question 66
What is "session forking"?

A) Creating parallel API sessions  
B) Branching conversation state for parallel exploration of different approaches  
C) Forking the GitHub repository  
D) Process forking in Linux  

**Answer:** B

---

### Question 67
When should you use session forking?

A) For all parallel execution  
B) When exploring multiple strategies/perspectives simultaneously  
C) Never, it's inefficient  
D) Only for debugging  

**Answer:** B

---

### Question 68
**[SCENARIO]** You want to generate 3 different report styles (formal, casual, technical) from the same data. What pattern should you use?

A) Sequential execution with style parameter  
B) Session forking—fork into 3 branches with different style contexts  
C) Single agent with multi-style output  
D) Three separate coordinator instances  

**Answer:** B

---

### Question 69
What is the primary cost consideration with session forking?

A) Memory usage  
B) Each fork is a separate API call—costs multiply  
C) CPU overhead  
D) Network bandwidth  

**Answer:** B

---

### Question 70
How do you implement session forking in Python?

A) `session.fork()`  
B) `copy.deepcopy(conversation_history)`  
C) `threading.fork()`  
D) Native OS fork  

**Answer:** B

---

### Question 71
**[MULTIPLE SELECT]** Valid use cases for session forking:

A) Scenario analysis (optimistic vs. pessimistic forecasts)  
B) Multi-perspective reasoning (technical vs. business view)  
C) A/B testing content variations  
D) Retrying failed API calls  
E) Load balancing  

**Answer:** A, B, C

---

### Question 72
What happens to forked sessions after completion?

A) They automatically merge  
B) The coordinator synthesizes insights from each fork  
C) They continue independently forever  
D) The longest fork wins  

**Answer:** B

---

### Question 73
Can you fork a fork (nested forking)?

A) No, only one level allowed  
B) Yes, but it increases complexity and cost exponentially  
C) Yes, with no downsides  
D) No, it causes API errors  

**Answer:** B

---

### Question 74
**[SCENARIO]** You fork a session into 5 branches, each generating 2,000 tokens. What's the approximate token cost?

A) 2,000 tokens (shared)  
B) 4,000 tokens (one fork)  
C) 10,000+ tokens (5 independent calls)  
D) 2,000 tokens (deduplicated)  

**Answer:** C

---

### Question 75
What is the main difference between parallel execution and session forking?

A) No difference, they're the same  
B) Parallel execution = independent tasks; session forking = exploring variations of same task  
C) Parallel uses threads, forking uses processes  
D) Forking is faster  

**Answer:** B

---

### Question 76
How do you merge forked session results?

A) Automatic API-level merge  
B) Coordinator synthesizes with explicit comparison prompts  
C) Take the first completed result  
D) Average the outputs  

**Answer:** B

---

### Question 77
**[SCENARIO]** Your parallel execution occasionally fails when 3+ agents run concurrently. What's the likely cause?

A) API rate limits  
B) Context isolation failure  
C) Agent confusion  
D) Session forking conflict  

**Answer:** A

---

### Question 78
What is "embarrassingly parallel" in multi-agent context?

A) Tasks so simple they're embarrassing  
B) Tasks with no dependencies that can run fully in parallel  
C) Tasks that fail when parallelized  
D) Deprecated parallel execution pattern  

**Answer:** B

---

### Question 79
**[MULTIPLE SELECT]** Best practices for parallel execution:

A) Always prefer parallel over sequential  
B) Implement timeout handling for each parallel task  
C) Use try-except to handle individual task failures  
D) Return exceptions with `return_exceptions=True` in asyncio.gather  
E) Never use parallel execution in production  

**Answer:** B, C, D

---

### Question 80
What monitoring is essential for parallel execution?

A) Per-task latency and success rates  
B) Only total system latency  
C) Agent memory usage  
D) Network packet loss  

**Answer:** A

---
