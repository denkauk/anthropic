"""
Multi-Agent Orchestration System - Production Implementation
Demonstrates: Hub-and-Spoke, Context Isolation, Parallel Execution, Optimal Task Decomposition

Architecture:
    Coordinator (Hub) ──┬──> Research Agent (Spoke 1) - Data gathering
                        └──> Strategy Agent (Spoke 2) - Analysis & recommendations

Context Flow: Explicit isolation via AgentContext dataclass
Execution: Supports both sequential and parallel modes
"""

import os
import logging
import asyncio
import copy
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from dotenv import load_dotenv
from anthropic import Anthropic, AsyncAnthropic, APIError

# ============================================================================
# ENVIRONMENT SETUP
# ============================================================================
load_dotenv()  # Load ANTHROPIC_API_KEY from .env file

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(name)-15s | %(levelname)-8s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


# ============================================================================
# THEORY MAPPING: Context Isolation (Section 1)
# AgentContext ensures each subagent receives ONLY necessary information
# ============================================================================

@dataclass
class AgentContext:
    """
    Explicit context container for subagent isolation.

    Prevents token bloat by ensuring subagents receive:
    - Only their specific task
    - Only relevant data (not full conversation history)
    - Clear execution parameters
    """
    task_id: str
    task_description: str
    input_data: Dict[str, Any]
    constraints: Optional[Dict[str, Any]] = None
    metadata: Dict[str, str] = field(default_factory=dict)

    def get_token_estimate(self) -> int:
        """Estimate token count for monitoring context size"""
        content = f"{self.task_description} {str(self.input_data)}"
        return len(content) // 4  # Rough estimate: 1 token ≈ 4 characters


class ExecutionMode(Enum):
    """Execution strategy for subagent coordination"""
    SEQUENTIAL = "sequential"  # Tasks run one after another
    PARALLEL = "parallel"  # Independent tasks run concurrently


# ============================================================================
# THEORY MAPPING: Session Forking (Section 3)
# Enables parallel exploration of different solution approaches
# ============================================================================

class SessionManager:
    """
    Manages conversation sessions and forking for parallel exploration.

    Use case: When you need to explore multiple strategies simultaneously
    (e.g., conservative vs. aggressive recommendations)
    """

    def __init__(self):
        self.sessions: Dict[str, List[Dict[str, str]]] = {}
        logger.info("SessionManager initialized")

    def create_session(self, session_id: str, initial_context: str = "") -> None:
        """Create a new conversation session"""
        self.sessions[session_id] = []
        if initial_context:
            self.sessions[session_id].append({
                "role": "user",
                "content": initial_context
            })
        logger.info(f"Created session: {session_id}")

    def fork_session(self, parent_id: str, fork_id: str) -> bool:
        """
        Fork a session for branched exploration.

        Creates a deep copy of parent session state so the fork can
        diverge independently without affecting the parent.
        """
        if parent_id not in self.sessions:
            logger.error(f"Cannot fork: parent session {parent_id} not found")
            return False

        # Deep copy to ensure complete isolation
        self.sessions[fork_id] = copy.deepcopy(self.sessions[parent_id])
        logger.info(f"Forked session {parent_id} → {fork_id}")
        return True

    def get_session(self, session_id: str) -> List[Dict[str, str]]:
        """Retrieve session conversation history"""
        return self.sessions.get(session_id, [])


# ============================================================================
# BASE AGENT CLASS
# ============================================================================

class BaseAgent:
    """
    Foundation for all agents with shared capabilities.
    Provides both synchronous and asynchronous API calling.
    """

    def __init__(self, name: str, role: str, specialization: str):
        self.name = name
        self.role = role
        self.specialization = specialization
        self.client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.async_client = AsyncAnthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.model = "claude-haiku-4-5"
        self.call_count = 0

        logger.info(f"✓ Initialized {self.name} | Role: {self.role}")

    def _build_system_prompt(self) -> str:
        """Construct role-specific system prompt"""
        return f"""You are {self.name}, a specialized AI agent.

Role: {self.role}
Specialization: {self.specialization}

Core Principles:
1. Focus ONLY on tasks within your specialization
2. Provide structured, actionable outputs
3. Be concise but comprehensive
4. Flag if a task is outside your expertise

You are part of a multi-agent system. Stay within your scope."""

    def _call_claude(self, user_message: str, max_tokens: int = 2000) -> str:
        """
        Synchronous API call to Claude.

        THEORY MAPPING: Context Isolation (Section 1)
        - Only passes user_message (isolated context)
        - No conversation history unless explicitly provided
        """
        try:
            self.call_count += 1
            logger.info(f"{self.name} → API call #{self.call_count}")

            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=self._build_system_prompt(),
                messages=[{"role": "user", "content": user_message}]
            )

            result = response.content[0].text
            tokens_used = response.usage.input_tokens + response.usage.output_tokens

            logger.info(f"{self.name} ← Response received | Tokens: {tokens_used}")
            return result

        except APIError as e:
            logger.error(f"{self.name} API Error: {e.status_code} - {e.message}")
            raise
        except Exception as e:
            logger.error(f"{self.name} Unexpected error: {str(e)}")
            raise

    async def _call_claude_async(self, user_message: str, max_tokens: int = 2000) -> str:
        """
        Asynchronous API call for parallel execution.

        THEORY MAPPING: Parallel Execution (Section 3)
        - Enables concurrent subagent execution
        - Reduces total latency when tasks are independent
        """
        try:
            self.call_count += 1
            logger.info(f"{self.name} → Async API call #{self.call_count}")

            response = await self.async_client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=self._build_system_prompt(),
                messages=[{"role": "user", "content": user_message}]
            )

            result = response.content[0].text
            tokens_used = response.usage.input_tokens + response.usage.output_tokens

            logger.info(f"{self.name} ← Async response | Tokens: {tokens_used}")
            return result

        except APIError as e:
            logger.error(f"{self.name} Async API Error: {e.status_code}")
            raise
        except Exception as e:
            logger.error(f"{self.name} Async error: {str(e)}")
            raise


# ============================================================================
# THEORY MAPPING: Hub-and-Spoke Architecture (Section 1)
# Coordinator = Hub, manages all orchestration logic
# ============================================================================

class CoordinatorAgent(BaseAgent):
    """
    Coordinator (Hub) Agent

    Responsibilities:
    1. Receive complex user queries
    2. Decompose into optimal subtasks (avoiding over-fragmentation)
    3. Route tasks to specialized subagents with isolated context
    4. Aggregate results into coherent final output
    5. Manage execution strategy (sequential vs. parallel)

    DOES NOT: Perform domain-specific work (research, analysis, etc.)
    """

    def __init__(self):
        super().__init__(
            name="CoordinatorAgent",
            role="Orchestration Hub",
            specialization="Task decomposition and workflow management"
        )
        self.session_manager = SessionManager()

    def decompose_task(self, user_request: str) -> Dict[str, AgentContext]:
        """
        THEORY MAPPING: Task Decomposition (Section 4)

        Applies optimal decomposition principles:
        - NOT too narrow (avoiding coverage gaps)
        - NOT too broad (maintaining specialization benefits)
        - Each task has sufficient context for meaningful output
        """

        logger.info("🔍 Starting task decomposition...")

        # Use Claude to intelligently decompose the task
        decomposition_prompt = f"""Analyze this user request and decompose it into subtasks for a multi-agent system.

User Request: {user_request}

Available Agents:
1. Research Agent: Data gathering, information retrieval, fact-finding
2. Strategy Agent: Analysis, synthesis, recommendations, decision-making

Decomposition Rules:
- Create 2-3 tasks maximum (avoid over-fragmentation)
- Each task should be substantial enough to require specialist expertise
- Ensure tasks have clear boundaries but sufficient context
- Identify if tasks can run in parallel or must be sequential

Return your response in this EXACT format:
TASK_1_TYPE: [research/strategy]
TASK_1_DESC: [detailed description]
TASK_1_INPUTS: [what data/context this task needs]
TASK_1_DEPENDS: [none OR task number it depends on]

TASK_2_TYPE: [research/strategy]
TASK_2_DESC: [detailed description]
TASK_2_INPUTS: [what data/context this task needs]
TASK_2_DEPENDS: [none OR task number it depends on]

EXECUTION_MODE: [sequential/parallel]"""

        response = self._call_claude(decomposition_prompt, max_tokens=1500)

        # Parse the structured response
        tasks = {}
        current_task = None
        execution_mode = ExecutionMode.SEQUENTIAL

        for line in response.strip().split('\n'):
            line = line.strip()
            if line.startswith('TASK_') and '_TYPE:' in line:
                task_num = line.split('_')[1]
                agent_type = line.split(':')[1].strip()
                current_task = f"task_{task_num}"
                tasks[current_task] = {
                    'agent_type': agent_type,
                    'description': '',
                    'inputs': '',
                    'depends_on': 'none'
                }
            elif line.startswith('TASK_') and current_task:
                if '_DESC:' in line:
                    tasks[current_task]['description'] = line.split(':', 1)[1].strip()
                elif '_INPUTS:' in line:
                    tasks[current_task]['inputs'] = line.split(':', 1)[1].strip()
                elif '_DEPENDS:' in line:
                    tasks[current_task]['depends_on'] = line.split(':', 1)[1].strip()
            elif line.startswith('EXECUTION_MODE:'):
                mode = line.split(':')[1].strip().lower()
                execution_mode = ExecutionMode.PARALLEL if 'parallel' in mode else ExecutionMode.SEQUENTIAL

        # Convert to AgentContext objects with explicit isolation
        agent_contexts = {}
        for task_id, task_info in tasks.items():
            context = AgentContext(
                task_id=task_id,
                task_description=task_info['description'],
                input_data={
                    'original_request': user_request,
                    'required_inputs': task_info['inputs']
                },
                constraints={'depends_on': task_info['depends_on']},
                metadata={
                    'agent_type': task_info['agent_type'],
                    'execution_mode': execution_mode.value,
                    'timestamp': datetime.now().isoformat()
                }
            )
            agent_contexts[task_id] = context

            # Log token estimate to monitor context size
            tokens = context.get_token_estimate()
            logger.info(f"  ✓ {task_id} | Agent: {task_info['agent_type']} | ~{tokens} tokens")

        logger.info(f"✓ Decomposition complete | Tasks: {len(agent_contexts)} | Mode: {execution_mode.value}")
        return agent_contexts, execution_mode

    def orchestrate_sequential(
            self,
            user_request: str,
            research_agent: 'ResearchAgent',
            strategy_agent: 'StrategyAgent'
    ) -> str:
        """
        Sequential orchestration: Tasks execute one after another.
        Use when tasks have dependencies (Task 2 needs Task 1's output).
        """
        logger.info("=" * 80)
        logger.info("ORCHESTRATION MODE: Sequential")
        logger.info("=" * 80)

        # Step 1: Decompose
        task_contexts, _ = self.decompose_task(user_request)

        # Step 2: Execute tasks in dependency order
        results = {}
        for task_id, context in task_contexts.items():
            agent_type = context.metadata['agent_type']

            # Check dependencies
            depends_on = context.constraints.get('depends_on', 'none')
            if depends_on != 'none' and depends_on in results:
                # Inject dependency results into context
                context.input_data['dependency_results'] = results[depends_on]

            # Route to appropriate agent
            if agent_type == 'research':
                logger.info(f"→ Routing {task_id} to Research Agent")
                results[task_id] = research_agent.execute(context)
            elif agent_type == 'strategy':
                logger.info(f"→ Routing {task_id} to Strategy Agent")
                results[task_id] = strategy_agent.execute(context)

        # Step 3: Synthesize final output
        return self._synthesize_results(user_request, results)

    async def orchestrate_parallel(
            self,
            user_request: str,
            research_agent: 'ResearchAgent',
            strategy_agent: 'StrategyAgent'
    ) -> str:
        """
        THEORY MAPPING: Parallel Execution (Section 3)

        Parallel orchestration: Independent tasks execute concurrently.
        Use when tasks have no dependencies - reduces total latency.
        """
        logger.info("=" * 80)
        logger.info("ORCHESTRATION MODE: Parallel")
        logger.info("=" * 80)

        # Step 1: Decompose
        task_contexts, _ = self.decompose_task(user_request)

        # Step 2: Execute all tasks concurrently
        tasks = []
        task_ids = []

        for task_id, context in task_contexts.items():
            agent_type = context.metadata['agent_type']
            task_ids.append(task_id)

            if agent_type == 'research':
                logger.info(f"→ Scheduling {task_id} for Research Agent (parallel)")
                tasks.append(research_agent.execute_async(context))
            elif agent_type == 'strategy':
                logger.info(f"→ Scheduling {task_id} for Strategy Agent (parallel)")
                tasks.append(strategy_agent.execute_async(context))

        # Execute all tasks concurrently
        logger.info(f"⚡ Executing {len(tasks)} tasks in parallel...")
        task_results = await asyncio.gather(*tasks, return_exceptions=True)

        # Map results back to task IDs
        results = {}
        for task_id, result in zip(task_ids, task_results):
            if isinstance(result, Exception):
                logger.error(f"Task {task_id} failed: {result}")
                results[task_id] = f"ERROR: {str(result)}"
            else:
                results[task_id] = result

        # Step 3: Synthesize final output
        return self._synthesize_results(user_request, results)

    def _synthesize_results(self, original_request: str, results: Dict[str, str]) -> str:
        """
        Aggregate subagent outputs into coherent final response.

        The Coordinator performs synthesis (meta-work), not domain analysis.
        """
        logger.info("🔄 Synthesizing results from subagents...")

        synthesis_prompt = f"""You are a coordinator agent synthesizing results from specialized subagents.

Original User Request: {original_request}

Subagent Results:
"""
        for task_id, result in results.items():
            synthesis_prompt += f"\n--- {task_id.upper()} ---\n{result}\n"

        synthesis_prompt += """
Your task: Create a coherent, comprehensive final response that:
1. Integrates all subagent findings
2. Addresses the original user request completely
3. Maintains logical flow and structure
4. Removes redundancy between subagent outputs

Provide the final synthesized response:"""

        final_output = self._call_claude(synthesis_prompt, max_tokens=3000)
        logger.info("✓ Synthesis complete")
        return final_output


# ============================================================================
# SUBAGENT 1: Research Agent (Spoke)
# ============================================================================

class ResearchAgent(BaseAgent):
    """
    Research Agent (Spoke)

    Specialization: Data gathering, information retrieval, fact-finding

    THEORY MAPPING: Context Isolation (Section 1)
    - Receives ONLY task-specific context via AgentContext
    - No access to other agents' work or full conversation history
    - Focuses purely on research within provided constraints
    """

    def __init__(self):
        super().__init__(
            name="ResearchAgent",
            role="Information Specialist",
            specialization="Data gathering, research, and information synthesis"
        )

    def execute(self, context: AgentContext) -> str:
        """Synchronous execution for sequential workflows"""
        logger.info(f"📊 Research Agent executing: {context.task_id}")
        logger.info(f"   Context size: ~{context.get_token_estimate()} tokens")

        # Build isolated prompt with only necessary context
        prompt = self._build_research_prompt(context)
        result = self._call_claude(prompt, max_tokens=2500)

        logger.info(f"✓ Research complete for {context.task_id}")
        return result

    async def execute_async(self, context: AgentContext) -> str:
        """Asynchronous execution for parallel workflows"""
        logger.info(f"📊 Research Agent executing (async): {context.task_id}")

        prompt = self._build_research_prompt(context)
        result = await self._call_claude_async(prompt, max_tokens=2500)

        logger.info(f"✓ Research complete (async) for {context.task_id}")
        return result

    def _build_research_prompt(self, context: AgentContext) -> str:
        """
        Construct research prompt with explicit context isolation.
        Only includes what's in the AgentContext - nothing more.
        """
        prompt = f"""Research Task: {context.task_description}

Required Focus: {context.input_data.get('required_inputs', 'General research')}

Original Context: {context.input_data.get('original_request', 'N/A')}
"""

        # Include dependency results if present
        if 'dependency_results' in context.input_data:
            prompt += f"\nPrevious Task Results:\n{context.input_data['dependency_results']}\n"

        prompt += """
Conduct thorough research and provide:
1. Key findings and data points
2. Relevant context and background
3. Sources or reasoning for conclusions
4. Any limitations or gaps in available information

Structure your response clearly with headers and bullet points."""

        return prompt


# ============================================================================
# SUBAGENT 2: Strategy Agent (Spoke)
# ============================================================================

class StrategyAgent(BaseAgent):
    """
    Strategy Agent (Spoke)

    Specialization: Analysis, synthesis, strategic recommendations

    THEORY MAPPING: Context Isolation (Section 1)
    - Receives research findings via explicit context passing
    - Does NOT see research agent's internal reasoning or full history
    - Focuses on analysis and strategic thinking
    """

    def __init__(self):
        super().__init__(
            name="StrategyAgent",
            role="Strategic Advisor",
            specialization="Analysis, synthesis, and strategic recommendations"
        )

    def execute(self, context: AgentContext) -> str:
        """Synchronous execution for sequential workflows"""
        logger.info(f"🎯 Strategy Agent executing: {context.task_id}")
        logger.info(f"   Context size: ~{context.get_token_estimate()} tokens")

        prompt = self._build_strategy_prompt(context)
        result = self._call_claude(prompt, max_tokens=2500)

        logger.info(f"✓ Strategy complete for {context.task_id}")
        return result

    async def execute_async(self, context: AgentContext) -> str:
        """Asynchronous execution for parallel workflows"""
        logger.info(f"🎯 Strategy Agent executing (async): {context.task_id}")

        prompt = self._build_strategy_prompt(context)
        result = await self._call_claude_async(prompt, max_tokens=2500)

        logger.info(f"✓ Strategy complete (async) for {context.task_id}")
        return result

    def _build_strategy_prompt(self, context: AgentContext) -> str:
        """Construct strategy prompt with explicit context isolation"""
        prompt = f"""Strategic Analysis Task: {context.task_description}

Required Focus: {context.input_data.get('required_inputs', 'General analysis')}

Original Context: {context.input_data.get('original_request', 'N/A')}
"""

        # Include research findings if present
        if 'dependency_results' in context.input_data:
            prompt += f"\nResearch Findings:\n{context.input_data['dependency_results']}\n"

        prompt += """
Provide strategic analysis including:
1. Key insights and patterns
2. Strategic implications
3. Actionable recommendations
4. Risk considerations
5. Implementation priorities

Structure your response with clear sections and specific, actionable guidance."""

        return prompt


# ============================================================================
# DEMONSTRATION & MAIN EXECUTION
# ============================================================================

def print_section_header(title: str):
    """Pretty print section headers"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80 + "\n")


async def main():
    """
    Main execution demonstrating all theoretical concepts:
    1. Hub-and-Spoke Architecture
    2. Context Isolation
    3. Task Decomposition
    4. Sequential vs. Parallel Execution
    """

    # Verify API key
    if not os.getenv("ANTHROPIC_API_KEY"):
        logger.error("ANTHROPIC_API_KEY not found in environment")
        raise ValueError("Please set ANTHROPIC_API_KEY in your .env file")

    print_section_header("MULTI-AGENT ORCHESTRATION SYSTEM - Production Demo")

    # Initialize agents (Hub + Spokes)
    logger.info("Initializing multi-agent system...")
    coordinator = CoordinatorAgent()
    research_agent = ResearchAgent()
    strategy_agent = StrategyAgent()
    logger.info("✓ All agents initialized\n")

    # Example: Complex enterprise query requiring multiple specialists
    user_request = """
    Our company is considering implementing a multi-agent AI system for customer support.

    We need:
    1. A comprehensive analysis of multi-agent architectures (hub-and-spoke vs. mesh vs. hierarchical)
    2. Implementation best practices specific to customer support use cases
    3. A risk assessment covering technical, operational, and cost factors
    4. Strategic recommendations with a 6-month implementation roadmap

    Please provide detailed insights that our technical leadership can use for decision-making.
    """

    print(f"User Request:\n{user_request.strip()}\n")

    # ========================================================================
    # DEMONSTRATION 1: Sequential Execution
    # ========================================================================
    print_section_header("DEMONSTRATION 1: Sequential Execution")
    print("Use case: Tasks have dependencies (strategy needs research findings)\n")

    try:
        sequential_result = coordinator.orchestrate_sequential(
            user_request=user_request,
            research_agent=research_agent,
            strategy_agent=strategy_agent
        )

        print_section_header("SEQUENTIAL EXECUTION - FINAL RESULT")
        print(sequential_result)
        print("\n" + "=" * 80)

    except Exception as e:
        logger.error(f"Sequential execution failed: {str(e)}")
        raise

    # ========================================================================
    # DEMONSTRATION 2: Parallel Execution
    # ========================================================================
    print_section_header("DEMONSTRATION 2: Parallel Execution")
    print("Use case: Independent tasks that can run concurrently\n")

    # Modify request for independent tasks
    parallel_request = """
    Provide two independent analyses:

    1. Research the current state of multi-agent AI systems in enterprise customer support
    2. Develop a strategic framework for evaluating AI implementation readiness

    These are independent analyses that don't depend on each other.
    """

    print(f"Modified Request (for parallel demo):\n{parallel_request.strip()}\n")

    try:
        parallel_result = await coordinator.orchestrate_parallel(
            user_request=parallel_request,
            research_agent=research_agent,
            strategy_agent=strategy_agent
        )

        print_section_header("PARALLEL EXECUTION - FINAL RESULT")
        print(parallel_result)
        print("\n" + "=" * 80)

    except Exception as e:
        logger.error(f"Parallel execution failed: {str(e)}")
        raise

    # ========================================================================
    # DEMONSTRATION 3: Session Forking (Bonus)
    # ========================================================================
    print_section_header("DEMONSTRATION 3: Session Forking")
    print("Use case: Explore multiple strategic approaches in parallel\n")

    session_mgr = coordinator.session_manager
    session_mgr.create_session("main", "Enterprise AI implementation planning")

    # Fork into two exploration branches
    session_mgr.fork_session("main", "conservative_approach")
    session_mgr.fork_session("main", "aggressive_approach")

    logger.info("✓ Created 2 forked sessions for parallel strategy exploration")
    logger.info(f"  - conservative_approach: {len(session_mgr.get_session('conservative_approach'))} messages")
    logger.info(f"  - aggressive_approach: {len(session_mgr.get_session('aggressive_approach'))} messages")

    print("\n✓ Session forking demonstrated (see logs for details)")

    # ========================================================================
    # SUMMARY STATISTICS
    # ========================================================================
    print_section_header("EXECUTION SUMMARY")
    print(f"Total API calls made:")
    print(f"  - Coordinator: {coordinator.call_count}")
    print(f"  - Research Agent: {research_agent.call_count}")
    print(f"  - Strategy Agent: {strategy_agent.call_count}")
    print(f"  - TOTAL: {coordinator.call_count + research_agent.call_count + strategy_agent.call_count}")
    print("\n" + "=" * 80)


if __name__ == "__main__":
    try:
        # Run async main
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Execution interrupted by user")
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}", exc_info=True)
        raise