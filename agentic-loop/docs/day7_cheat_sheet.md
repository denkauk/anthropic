```markdown

# Day 7: Cheat Sheet - Domain 1.1 Quick Reference


## 🎯 Exam Day Quick Reference


### Stop Reason Values (MEMORIZE THESE)


| stop_reason | Meaning | Action |

|------------|---------|--------|

| `end_turn` | Model completed response | ✅ TERMINATE loop |

| `tool_use` | Model wants to use tools | ✅ CONTINUE loop (execute tools) |

| `max_tokens` | Response truncated | ⚠️ Handle truncation |

| `stop_sequence` | Custom stop hit | Based on configuration |


**Exam Critical:** `stop_reason` evaluation is PRIMARY loop control!


---


## 🔄 Agentic Loop Pattern (Core Architecture)


```python

from dotenv import load_dotenv

load_dotenv()


from anthropic import Anthropic


client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

messages = [{"role": "user", "content": "..."}]


iterations = 0

MAX_ITERATIONS = 20  # SAFETY NET ONLY


while iterations < MAX_ITERATIONS:  # Safety condition

    iterations += 1

    

    response = client.messages.create(

        model="claude-haiku-4-5",

        max_tokens=4096,

        messages=messages,

        tools=[...]  # If using tools

    )

    

    # PRIMARY CONTROL: stop_reason evaluation

    if response.stop_reason == "end_turn":

        # Natural completion - extract response and TERMINATE

        break

    

    elif response.stop_reason == "tool_use":

        # Add assistant message

        messages.append({"role": "assistant", "content": response.content})

        

        # Execute ALL tools

        tool_results = []

        for tool_use in [b for b in response.content if b.type == "tool_use"]:

            result = execute_tool(tool_use.name, tool_use.input)

            tool_results.append({

                "type": "tool_result",

                "tool_use_id": tool_use.id,

                "content": json.dumps(result)

            })

        

        # Add tool results

        messages.append({"role": "user", "content": tool_results})

        

        # CONTINUE LOOP

        continue

    

    else:

        # Handle other stop_reasons

        break

```


---


## 📋 Message Structure (MUST FOLLOW)


### Role Alternation

```python

# CORRECT: Strict user/assistant alternation

[

    {"role": "user", "content": "Query"},

    {"role": "assistant", "content": [...]},  # May contain tool_use

    {"role": "user", "content": [...]},       # Tool results

    {"role": "assistant", "content": [...]}   # Final response

]

```


### Tool Result Format

```python

# CORRECT structure

{

    "role": "user",

    "content": [

        {

            "type": "tool_result",

            "tool_use_id": "toolu_123",  # REQUIRED: from tool_use block

            "content": '{"result": "data"}'  # JSON string

        }

    ]

}

```


---


## 🔧 Tool Definition Pattern


```python

{

    "name": "tool_name",  # Unique identifier

    "description": "Clear description for model understanding",

    "input_schema": {

        "type": "object",

        "properties": {

            "param1": {

                "type": "string",

                "description": "Parameter description"

            }

        },

        "required": ["param1"]  # Required parameters

    }

}

```


---


## ❌ Anti-Patterns (AVOID THESE)


### ❌ Anti-Pattern 1: Natural Language Termination

```python

# WRONG

if "I'm done" in response_text or "complete" in response_text:

    break

```


### ✅ Correct Pattern

```python

# RIGHT

if response.stop_reason == "end_turn":

    break

```


### ❌ Anti-Pattern 2: Iteration as Primary Control

```python

# WRONG

for i in range(10):  # Always 10 iterations

    response = ...

```


### ✅ Correct Pattern

```python

# RIGHT

while response.stop_reason == "tool_use" and iterations < MAX_ITERATIONS:

    response = ...

```


### ❌ Anti-Pattern 3: Malformed Tool Results

```python

# WRONG

messages.append({

    "role": "user",

    "content": str(result)  # Missing structure

})

```


### ✅ Correct Pattern

```python

# RIGHT

messages.append({

    "role": "user",

    "content": [{

        "type": "tool_result",

        "tool_use_id": tool_use.id,

        "content": json.dumps(result)

    }]

})

```


---


## 🎓 The 6 Key Scenarios


1. **Single-Turn Tool Use**: Query → Tool → Response

2. **Sequential Chain**: Query → Tool A → Tool B → Tool C → Response

3. **Parallel Execution**: Query → [Tool A, B, C] → Response

4. **Iterative Refinement**: Query → Response → Feedback → Refined Response

5. **Error Recovery**: Query → Tool → Error → Retry → Success

6. **Human-in-Loop**: Query → Tool → Approval → Continue/Abort


---


## 🏗️ State Management Best Practices


```python

@dataclass

class ConversationState:

    messages: List[Dict[str, Any]]

    iterations: int = 0

    total_tokens: int = 0

    tool_calls: int = 0

    

    def add_user_message(self, content):

        self.messages.append({"role": "user", "content": content})

    

    def add_assistant_message(self, content):

        self.messages.append({"role": "assistant", "content": content})

```


---


## 🛡️ Error Handling Pattern


```python

from anthropic import APIError, RateLimitError

import time


MAX_RETRIES = 3


for attempt in range(MAX_RETRIES):

    try:

        response = client.messages.create(...)

        break  # Success

    

    except RateLimitError:

        if attempt < MAX_RETRIES - 1:

            wait = 2 ** attempt  # Exponential backoff

            time.sleep(wait)

            continue

        raise

    

    except APIError as e:

        # Handle other API errors

        logger.error(f"API error: {e}")

        raise

```


---


## 📊 Key Metrics to Track


- **Iterations**: Loop count (safety monitoring)

- **Token Usage**: Input + output tokens

- **Tool Calls**: Number of tool executions

- **Stop Reasons**: Distribution of termination reasons

- **Errors**: Rate limit hits, tool failures


---


## 🎯 Exam Strategy


### What to Memorize

1. All `stop_reason` values and meanings

2. Tool result structure (exact format)

3. Message role alternation rules

4. Anti-patterns and why they're wrong


### Common Question Patterns

- "What is the PRIMARY mechanism for...?" → stop_reason

- "How should you handle stop_reason: 'tool_use'?" → Execute tools, continue

- "What's wrong with this code?" → Identify anti-pattern

- "What's the correct format for...?" → Know exact structure


### Red Flags in Answers

- Any mention of parsing natural language for control

- Iteration count as primary termination

- Missing tool_use_id in tool results

- No error handling or retries


---


## ⚡ Quick Wins


### Before Loop

```python

load_dotenv()  # ALWAYS first

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

```


### Loop Control

```python

while iterations < MAX_ITERATIONS:  # Safety

    if response.stop_reason == "end_turn":  # Primary

        break

```


### Tool Execution

```python

# Execute ALL tools in response

for tool_use in [b for b in response.content if b.type == "tool_use"]:

    # Execute and collect results

```


---


## 📚 Task Statement Mapping


| Task Statement | Key Concept |

|----------------|-------------|

| 1.1.1 | Message API conversation flow |

| 1.1.2 | stop_reason evaluation |

| 1.1.3 | Tool use lifecycle |

| 1.1.4 | Loop termination logic |

| 1.1.5 | Conversation state management |


---


## ✅ Pre-Exam Checklist


- [ ] Can recite all stop_reason values from memory

- [ ] Can write tool_result structure without reference

- [ ] Can identify all 4 major anti-patterns

- [ ] Understand why iteration limits are safety nets

- [ ] Know the 6 key agentic scenarios

- [ ] Can explain role alternation requirements

- [ ] Understand parallel vs sequential tool execution


---


## 💡 Final Tips


1. **stop_reason is ALWAYS the answer** for loop control questions

2. **Structure over content**: API structure (stop_reason, tool_result) beats parsing text

3. **Explicit over implicit**: Always check stop_reason explicitly

4. **Safety nets, not primary control**: Iteration limits are fallbacks

5. **When in doubt**: Choose the most architectural/structural answer


---


## 🎓 Good Luck!


Remember: The exam tests architectural understanding, not memorization.

Understand the **WHY** behind each pattern, and you'll succeed!


**Passing Score**: 70%  

**Domain 1.1 Weight**: ~20% of exam  

**Time**: 90 minutes for 65 questions  


You've got this! 🚀

```


---


## Final Notes


This complete project structure provides:


1. ✅ **All files use `load_dotenv()` at the top** (before SDK initialization)

2. ✅ **Production-ready Python code** with type hints and error handling

3. ✅ **Complete daily breakdown** covering all 7 days

4. ✅ **Comprehensive documentation** for exam preparation

5. ✅ **Practical implementations** demonstrating core concepts

6. ✅ **Anti-pattern examples** with correct alternatives

7. ✅ **Practice questions** in exam style

8. ✅ **Quick reference materials** for exam day


### Getting Started


```bash

# 1. Setup

cd week1-agentic-loops

python -m venv venv

source venv/bin/activate

pip install -r requirements.txt


# 2. Configure

cp .env.template .env

# Edit .env with your ANTHROPIC_API_KEY


# 3. Run daily exercises

python src/day2_agentic_lifecycle.py

python src/day3_minimal_agent.py

python src/day4_antipatterns.py

python src/day5_practice_quiz.py

```


### Study Plan


- **Day 1**: Read `docs/day1_study_guide.md`

- **Day 2**: Run and study `day2_agentic_lifecycle.py`

- **Day 3**: Run and study `day3_minimal_agent.py`

- **Day 4**: Run and study `day4_antipatterns.py`

- **Days 5-6**: Complete `day5_practice_quiz.py` multiple times

- **Day 7**: Review `docs/day7_cheat_sheet.md` before exam


Good luck with your Claude Certified Architect Foundations exam! 🎓