# Practice Test 2: Multi-Agent Systems
## Claude Certified Architect Foundations - Domains 1.2–1.3

**Total Questions:** 100  
**Passing Score:** 70%  
**Time Limit:** 90 minutes  
**Format:** Multiple choice, multiple select, and scenario-based questions

---

## Section 1: Hub-and-Spoke Architecture (Questions 1-20)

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

## Section 2: Context Isolation & Passing (Questions 21-40)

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

## Section 3: Task Decomposition (Questions 41-60)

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

## Section 4: Parallel Execution & Session Forking (Questions 61-80)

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

## Section 5: Tool-Based Orchestration (Questions 81-90)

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

## Section 6: Advanced Scenarios & Best Practices (Questions 91-100)

### Question 91
**[COMPLEX SCENARIO]** Your system has Research → Analysis → Writing agents (sequential). Analysis agent occasionally returns incomplete output. How do you handle this architecturally?

A) Add validation step after Analysis with coordinator retry logic  
B) Give Writing agent raw research data as backup  
C) Increase Analysis agent max_tokens  
D) Restart entire pipeline  

**Answer:** A

---

### Question 92
What is "agent specialization decay"?

A) Agents becoming slower over time  
B) When agents start performing tasks outside their expertise due to poor decomposition  
C) Model performance degrading  
D) Loss of training data  

**Answer:** B

---

### Question 93
**[SCENARIO]** You notice your 3-agent system consistently uses 15,000 tokens, but competitors solve similar problems in 5,000. What's likely wrong?

A) Inefficient prompts  
B) Poor context isolation causing redundant information passing  
C) Using wrong model  
D) Need more agents  

**Answer:** B

---

### Question 94
What is "coordinator state management"?

A) Storing conversation history  
B) Tracking task completion, dependencies, and intermediate results during orchestration  
C) Managing API authentication  
D) Caching agent responses  

**Answer:** B

---

### Question 95
**[MULTIPLE SELECT]** Production-ready multi-agent systems must include:

A) Comprehensive logging per agent  
B) Retry logic with exponential backoff  
C) Token usage monitoring  
D) Hard-coded task decomposition for consistency  
E) Graceful degradation when subagents fail  

**Answer:** A, B, C, E

---

### Question 96
When should you use a mesh architecture instead of hub-and-spoke?

A) When agents need peer-to-peer negotiation and consensus  
B) Always—it's superior to hub-and-spoke  
C) Never—hub-and-spoke is always better  
D) When you have more than 5 agents  

**Answer:** A

---

### Question 97
**[SCENARIO]** Your coordinator synthesis step is producing lower quality outputs than individual subagents. What's the problem?

A) Coordinator needs a better model  
B) Synthesis prompt likely discarding important subagent nuance  
C) Subagents are too specialized  
D) Context isolation is too strict  

**Answer:** B

---

### Question 98
What is "agent waterfall" in multi-agent systems?

A) Sequential execution pattern with dependency chain  
B) Cascading failures across agents  
C) Exponentially increasing context  
D) Hierarchical agent structure  

**Answer:** A

---

### Question 99
**[COMPLEX SCENARIO]** Design decision: Your system needs to handle both simple queries (single agent) and complex ones (multi-agent). What architecture?

A) Always use multi-agent for consistency  
B) Coordinator determines complexity and uses single-agent fast path or multi-agent  
C) Two separate systems  
D) Ask user which to use  

**Answer:** B

---

### Question 100
What is the most critical success factor for production multi-agent systems?

A) Using the most powerful models  
B) Maximizing parallelization  
C) Clear orchestration logic with proper context isolation and error handling  
D) Minimizing agent count  

**Answer:** C

---

# Answer Key Summary

## Section 1 (Hub-and-Spoke): 1-20
1.B 2.C 3.A 4.B 5.B 6.B 7.A,B,D 8.B 9.B 10.B  
11.B 12.C 13.A,B,D,E 14.C 15.B 16.B 17.C 18.B 19.A 20.A

## Section 2 (Context Isolation): 21-40
21.B 22.B 23.A 24.B 25.A,C,E 26.B 27.B 28.B 29.B 30.B  
31.A,B,D 32.C 33.A 34.B 35.A 36.B 37.B 38.A 39.A,B,D,E 40.B

## Section 3 (Task Decomposition): 41-60
41.B 42.B 43.C 44.C 45.A,C,E 46.B 47.B 48.B 49.B 50.B  
51.A,B,C,E 52.B 53.B 54.B 55.B 56.A 57.A,B,C,E 58.B 59.A 60.B

## Section 4 (Parallel & Forking): 61-80
61.B 62.C 63.B 64.C 65.A,B,D 66.B 67.B 68.B 69.B 70.B  
71.A,B,C 72.B 73.B 74.C 75.B 76.B 77.A 78.B 79.B,C,D 80.A

## Section 5 (Tool-Based): 81-90
81.B 82.B 83.B 84.B 85.A,B,C 86.B 87.B 88.B 89.B 90.A,B,C

## Section 6 (Advanced): 91-100
91.A 92.B 93.B 94.B 95.A,B,C,E 96.A 97.B 98.A 99.B 100.C

---

# Scoring Guide

- **90-100**: Expert level - Ready for complex multi-agent architectures
- **80-89**: Advanced - Strong understanding, minor gaps
- **70-79**: Passing - Competent, needs practice on advanced topics
- **Below 70**: Needs review - Revisit theory and code implementation

---

# Study Tips for Weak Areas

### If you struggled with Hub-and-Spoke (Q1-20):
- Review coordinator responsibilities vs. subagent responsibilities
- Practice identifying when tasks should be decomposed
- Study the code example's CoordinatorAgent class

### If you struggled with Context Isolation (Q21-40):
- Focus on the AgentContext dataclass pattern
- Calculate token savings from isolation exercises
- Review the token bloat quadratic growth concept

### If you struggled with Task Decomposition (Q41-60):
- Practice the "Goldilocks principle" on real user queries
- Study coverage gap examples
- Review the decompose_task() method implementation

### If you struggled with Parallel Execution (Q61-80):
- Understand dependency graphs and when parallel is safe
- Practice identifying independent vs. dependent tasks
- Review asyncio.gather() patterns

### If you struggled with Advanced Topics (Q81-100):
- Study production error handling patterns
- Review end-to-end orchestration flows
- Practice designing systems for both simple and complex queries

---

**Certification Tip:** The actual Claude Certified Architect exam emphasizes practical scenario-based questions. For each concept, ensure you can both explain it theoretically AND implement it in code.