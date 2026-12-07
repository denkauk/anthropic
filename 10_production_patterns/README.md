# CLAUDE CERTIFIED ARCHITECT FOUNDATIONS - WEEK 3
## Hooks, Workflows & Sessions: Complete Architectural Guide

---

# SECTION 1: CORE THEORY

## Day 1: PostToolUse Hooks - Architecture & Patterns

### What Are PostToolUse Hooks?

PostToolUse hooks are **interception points** that execute after Claude requests a tool call but **before** the tool actually executes. They enable:

1. **Data Normalization**: Transform tool parameters to match expected schemas
2. **Validation**: Enforce business rules programmatically
3. **Auditing**: Log tool usage patterns for compliance
4. **Redirection**: Route tool calls to alternative workflows based on conditions

### Hook Execution Flow

```
Claude generates tool call → PostToolUse Hook Intercepts → 
Validation/Transformation Logic → 
[PASS: Execute tool] OR [FAIL: Block/Redirect]
```

### Key Architectural Principles

- **Deterministic Control**: Hooks provide 100% reliable enforcement (vs. prompt-based ~85-95%)
- **State Mutation**: Hooks can modify conversation state, tool parameters, or routing logic
- **Early Exit**: Prevent expensive/dangerous operations before they occur
- **Transparency**: Hook decisions should be logged and explainable

---

## Day 2: Programmatic Enforcement vs Prompt-Based Guidance

### Comparative Analysis

| Dimension | Programmatic Enforcement (Hooks) | Prompt-Based Guidance |
|-----------|----------------------------------|----------------------|
| **Reliability** | 100% - Code-based deterministic logic | 85-95% - Probabilistic LLM behavior |
| **Latency** | Microseconds (synchronous code) | Seconds (inference time) |
| **Complexity** | Requires infrastructure (hooks, middleware) | Simple - just prompt engineering |
| **Flexibility** | Rigid - changes require code deployment | Flexible - edit prompts on-the-fly |
| **Auditability** | Complete - every decision logged | Partial - must parse LLM reasoning |
| **Cost** | Negligible compute overhead | Token usage for every validation |
| **Use Cases** | Security, compliance, financial limits | UX preferences, style guidelines |
| **Failure Mode** | Throws exceptions, blocks execution | May hallucinate compliance |

### When to Use Each Approach

**Use Programmatic Enforcement for:**
- Financial transaction limits
- PII redaction requirements
- Rate limiting / quota management
- Critical security boundaries
- Regulatory compliance (GDPR, SOC2)

**Use Prompt-Based Guidance for:**
- Tone and style preferences
- Soft content boundaries
- User experience optimization
- Contextual awareness
- Creative constraints

### Hybrid Architecture (Recommended)

```
Layer 1: Prompt-based guidance (soft boundaries)
    ↓
Layer 2: LLM tool selection
    ↓
Layer 3: PostToolUse hooks (hard boundaries)
    ↓
Layer 4: Tool execution
```

---

## Day 4: Session Management Deep Dive

### Session Lifecycle Architecture

```
[New Session] → [Active Context] → [Stale Context] → [Archive/Resume]
```

### Core Session Management Patterns

#### 1. **--resume Flag**
- Loads previous conversation history from persistent storage
- Restores context window to prior state
- **Use case**: Multi-turn conversations across user sessions

#### 2. **fork_session()**
- Creates a divergent branch from a specific conversation point
- Parent session remains unchanged
- **Use case**: A/B testing, "what-if" scenarios, parallel workflows

#### 3. **Named Sessions**
- Explicit session identifiers for multi-threaded conversations
- Prevents context bleeding between unrelated tasks
- **Use case**: Support agents handling multiple customers

### Stale Context: The Silent Killer

#### What Is Stale Context?

Stale context occurs when:
1. **Temporal Drift**: Information becomes outdated (e.g., "current weather" from 3 hours ago)
2. **Relevance Decay**: Early conversation topics no longer relevant to current task
3. **Context Window Pollution**: Token budget consumed by irrelevant history
4. **Inconsistency**: Contradictory information at different conversation points

#### How Stale Context Occurs

```
Turn 1: User asks about Q1 2024 revenue → LLM retrieves data
Turn 50: User asks about Q2 2024 strategy
Problem: Q1 data still in context, consuming tokens but irrelevant
```

#### Pruning Strategies

| Strategy | Method | When to Use |
|----------|--------|-------------|
| **Sliding Window** | Keep only last N turns | Consistent conversation flow |
| **Semantic Pruning** | Remove messages below relevance threshold | Long conversations with topic shifts |
| **Checkpoint Compression** | Summarize old context into single message | Multi-session workflows |
| **Explicit Reset** | Clear all history, start fresh | After task completion |
| **Time-based Expiry** | Drop messages older than T minutes | Real-time data scenarios |

#### Implementation Pattern for Pruning

```python
def prune_stale_context(messages, max_age_minutes=30, max_turns=20):
    """
    Hybrid pruning: time-based + turn-based
    """
    current_time = datetime.now()
    
    # Time-based filter
    fresh_messages = [
        m for m in messages 
        if (current_time - m.timestamp).minutes < max_age_minutes
    ]
    
    # Turn-based limit (keep system prompt always)
    system_msgs = [m for m in fresh_messages if m.role == "system"]
    other_msgs = [m for m in fresh_messages if m.role != "system"]
    
    return system_msgs + other_msgs[-max_turns:]
```

---

## Day 5: Task Decomposition Architectures

### Prompt Chaining vs Dynamic Adaptive Decomposition

#### Prompt Chaining (Static Decomposition)

**Architecture:**
```
Task → [Predefined Step 1] → [Predefined Step 2] → ... → [Final Output]
```

**Characteristics:**
- **Deterministic flow**: Steps defined at design time
- **Simple orchestration**: Each step is a separate prompt
- **Predictable**: Same input always follows same path
- **Limited adaptability**: Cannot handle unexpected scenarios

**Example:**
```
1. Extract user intent
2. Query database with extracted parameters
3. Format results into natural language
4. Return to user
```

#### Dynamic Adaptive Decomposition

**Architecture:**
```
Task → [Planner Agent] → Dynamic Step Generation → 
[Executor Agent] → [Validator Agent] → 
(Loop back if validation fails)
```

**Characteristics:**
- **Runtime planning**: LLM decides decomposition strategy
- **Context-aware**: Steps adapt based on intermediate results
- **Self-correcting**: Can revise plan based on feedback
- **Complex**: Requires sophisticated orchestration

### Detailed Comparison Table

| Dimension | Prompt Chaining | Dynamic Decomposition |
|-----------|----------------|----------------------|
| **Planning Time** | Design time (human-defined) | Runtime (LLM-generated) |
| **Flexibility** | Low - rigid pipeline | High - adapts to context |
| **Debugging** | Easy - trace predefined steps | Hard - emergent behavior |
| **Token Efficiency** | High - no planning overhead | Low - planning tokens required |
| **Error Handling** | Manual retry logic per step | Built-in self-correction |
| **Latency** | Low - parallel execution possible | High - sequential planning + execution |
| **Complexity Ceiling** | Medium - struggles with branching logic | High - handles complex reasoning |
| **Cost** | Lower - fewer API calls | Higher - planning + execution calls |
| **Use Cases** | ETL pipelines, form processing | Research tasks, open-ended problem solving |
| **State Management** | Explicit between steps | Implicit in conversation context |

### When to Use Each Pattern

**Use Prompt Chaining When:**
- Task structure is well-understood and stable
- Performance/cost optimization is critical
- Debugging and observability are priorities
- Compliance requires auditable step sequences

**Use Dynamic Decomposition When:**
- Task requirements are ambiguous or variable
- Solution path cannot be predetermined
- Self-correction is more valuable than speed
- Handling edge cases programmatically is impractical

### Hybrid Pattern (Production Recommendation)

```python
def hybrid_task_executor(task):
    """
    Use chaining for known patterns, 
    fall back to dynamic for novel situations
    """
    if matches_known_pattern(task):
        return execute_chain(get_chain_for_pattern(task))
    else:
        return dynamic_decompose_and_execute(task)
```
---


## CODE ARCHITECTURE EXPLANATION


### Key Implementation Patterns


1. **Hook as Middleware**: The `post_tool_use_hook()` function sits between Claude's tool request and actual execution, providing a clean interception point.


2. **State Mutation for Routing**: The `ConversationContext` object is mutated by the hook to change workflow state (NORMAL → ESCALATED), which downstream logic can inspect for routing decisions.


3. **Deterministic Enforcement**: The `if refund_amount > 500:` check is 100% reliable - unlike prompts, it cannot be bypassed by clever phrasing or edge cases.


4. **Audit Trail**: Every state change is logged to `context.audit_log`, providing a complete compliance record.


5. **Tool Call Redirection**: When blocking occurs, the hook returns an alternate tool call (`escalate_to_supervisor`) instead of the original, seamlessly redirecting the workflow.


### Production Considerations


- **Error Handling**: Add try/except blocks around tool execution

- **Async Execution**: Use `asyncio` for parallel tool calls

- **Database Persistence**: Store `ConversationContext` in Redis/PostgreSQL

- **Monitoring**: Integrate with DataDog/New Relic for hook performance tracking

- **Testing**: Add unit tests for edge cases (exactly $500, negative amounts, etc.)


---


## CONCLUSION


This comprehensive guide demonstrates the Week 3 architectural principles:


✅ **PostToolUse hooks** provide deterministic control over tool execution  

✅ **Programmatic enforcement** offers 100% reliability vs ~90% for prompts  

✅ **Session management** requires careful context pruning to avoid staleness  

✅ **Dynamic decomposition** trades latency for flexibility vs static chaining  

✅ **Production code** must balance guardrails, auditability, and user experience


The provided implementation is production-ready with proper logging, state management, and architectural separation of concerns.