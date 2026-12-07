"""

Multi-Agent Orchestration System - Day 3 Practical Task

Hub-and-Spoke Architecture with Explicit Context Passing


Architecture:

- Coordinator (Hub): Orchestrates task decomposition and manages workflow

- Research Agent (Spoke 1): Handles data gathering and information retrieval

- Analysis Agent (Spoke 2): Processes research data and formats final output


Context Flow:

User Request → Coordinator → Research Agent (with specific context)

                          ↓

           Research Results → Coordinator → Analysis Agent (with research context)

                                         ↓

                          Final Output → User

"""

import os

import logging

from typing import Dict, Any, List

from dataclasses import dataclass

from dotenv import load_dotenv

from anthropic import Anthropic, APIError

# Load environment variables at the very beginning

load_dotenv()

# Configure logging

logging.basicConfig(

    level=logging.INFO,

    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'

)

logger = logging.getLogger(__name__)


@dataclass
class AgentContext:
    """Encapsulates context passed between agents for explicit context management"""

    task: str

    data: Dict[str, Any]

    metadata: Dict[str, str]


class BaseAgent:
    """Base class for all agents with common functionality"""

    def __init__(self, name: str, role: str):

        self.name = name

        self.role = role

        self.client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

        self.model = "claude-haiku-4-5"

        logger.info(f"Initialized {self.name} with role: {self.role}")

    def _call_claude(self, system_prompt: str, user_message: str, max_tokens: int = 2000) -> str:

        """Internal method to call Claude API with error handling"""

        try:

            logger.info(f"{self.name} making API call...")

            response = self.client.messages.create(

                model=self.model,

                max_tokens=max_tokens,

                system=system_prompt,

                messages=[

                    {"role": "user", "content": user_message}

                ]

            )

            result = response.content[0].text

            logger.info(f"{self.name} received response (length: {len(result)} chars)")

            return result

        except APIError as e:

            logger.error(f"{self.name} API error: {str(e)}")

            raise

        except Exception as e:

            logger.error(f"{self.name} unexpected error: {str(e)}")

            raise


class CoordinatorAgent(BaseAgent):
    """

    Coordinator (Hub) Agent

    Responsibilities:

    - Receive user requests

    - Decompose tasks into subtasks

    - Route subtasks to appropriate subagents

    - Aggregate results

    """

    def __init__(self):

        super().__init__(name="Coordinator", role="Task Orchestrator")

    def decompose_task(self, user_request: str) -> Dict[str, str]:

        """Decompose user request into subtasks for subagents"""

        system_prompt = """You are a task coordinator. Your job is to analyze user requests 

        and break them down into two specific subtasks:

        1. A research/data gathering task

        2. An analysis/formatting task



        Return your response in this exact format:

        RESEARCH_TASK: [description of what needs to be researched]

        ANALYSIS_TASK: [description of how to analyze and format the results]"""

        user_message = f"User request: {user_request}\n\nDecompose this into research and analysis tasks."

        response = self._call_claude(system_prompt, user_message, max_tokens=1000)

        # Parse the response

        tasks = {}

        for line in response.strip().split('\n'):

            if line.startswith('RESEARCH_TASK:'):

                tasks['research'] = line.replace('RESEARCH_TASK:', '').strip()

            elif line.startswith('ANALYSIS_TASK:'):

                tasks['analysis'] = line.replace('ANALYSIS_TASK:', '').strip()

        logger.info(f"Decomposed into {len(tasks)} subtasks")

        return tasks

    def orchestrate(self, user_request: str, research_agent: 'ResearchAgent',

                    analysis_agent: 'AnalysisAgent') -> str:

        """

        Main orchestration method - coordinates the entire workflow

        Implements explicit context passing between agents

        """

        logger.info(f"=== Starting orchestration for request: {user_request[:50]}... ===")

        # Step 1: Decompose the task

        subtasks = self.decompose_task(user_request)

        # Step 2: Create context for Research Agent (explicit, isolated context)

        research_context = AgentContext(

            task=subtasks.get('research', ''),

            data={'original_request': user_request},

            metadata={'source': 'coordinator', 'agent': 'research'}

        )

        # Step 3: Execute research task

        logger.info("→ Routing to Research Agent")

        research_results = research_agent.execute(research_context)

        # Step 4: Create context for Analysis Agent (explicit, isolated context)

        # Only pass necessary information - not the entire history

        analysis_context = AgentContext(

            task=subtasks.get('analysis', ''),

            data={

                'research_findings': research_results,

                'original_request': user_request

            },

            metadata={'source': 'coordinator', 'agent': 'analysis'}

        )

        # Step 5: Execute analysis task

        logger.info("→ Routing to Analysis Agent")

        final_output = analysis_agent.execute(analysis_context)

        logger.info("=== Orchestration complete ===")

        return final_output


class ResearchAgent(BaseAgent):
    """

    Subagent 1 (Spoke): Research Agent

    Responsibilities:

    - Receive specific research tasks from coordinator

    - Gather and organize information

    - Return structured research findings

    """

    def __init__(self):
        super().__init__(name="ResearchAgent", role="Data Researcher")

    def execute(self, context: AgentContext) -> str:
        """

        Execute research task with explicit context

        Only has access to context provided by coordinator

        """

        logger.info(f"Research Agent executing task: {context.task[:50]}...")

        system_prompt = f"""You are a research specialist. Your role is: {self.role}



        You have been assigned a specific research task. Focus only on gathering relevant 

        information, facts, and data related to this task. Structure your findings clearly.



        Do not perform analysis or draw conclusions - just gather and organize information."""

        user_message = f"""Research Task: {context.task}


Context provided:

- Original Request: {context.data.get('original_request', 'N/A')}


Please conduct thorough research and provide structured findings."""

        research_results = self._call_claude(system_prompt, user_message, max_tokens=2000)

        logger.info(f"Research Agent completed task")

        return research_results


class AnalysisAgent(BaseAgent):
    """

    Subagent 2 (Spoke): Analysis Agent

    Responsibilities:

    - Receive research findings and analysis task from coordinator

    - Analyze and synthesize information

    - Format final output for user

    """

    def __init__(self):
        super().__init__(name="AnalysisAgent", role="Data Analyst")

    def execute(self, context: AgentContext) -> str:
        """

        Execute analysis task with explicit context

        Only has access to context provided by coordinator

        """

        logger.info(f"Analysis Agent executing task: {context.task[:50]}...")

        system_prompt = f"""You are an analysis specialist. Your role is: {self.role}



        You have been provided with research findings and an analysis task. Your job is to:

        1. Analyze the research data

        2. Synthesize insights

        3. Format the final output in a clear, user-friendly way



        Create a comprehensive but concise response."""

        user_message = f"""Analysis Task: {context.task}


Research Findings:

{context.data.get('research_findings', 'No data provided')}


Original User Request:

{context.data.get('original_request', 'N/A')}


Please analyze the research findings and provide a well-formatted final answer."""

        analysis_results = self._call_claude(system_prompt, user_message, max_tokens=2500)

        logger.info(f"Analysis Agent completed task")

        return analysis_results


def main():
    """Main execution function demonstrating the multi-agent system"""

    # Verify API key is loaded

    if not os.getenv("ANTHROPIC_API_KEY"):
        logger.error("ANTHROPIC_API_KEY not found in environment variables")

        raise ValueError("Please set ANTHROPIC_API_KEY in your .env file")

    print("=" * 80)

    print("Multi-Agent Orchestration System - Hub and Spoke Architecture")

    print("=" * 80)

    print()

    # Initialize all agents

    coordinator = CoordinatorAgent()

    research_agent = ResearchAgent()

    analysis_agent = AnalysisAgent()

    # Example user request

    user_request = """

    I need to understand the key benefits and potential risks of implementing 

    multi-agent AI systems in enterprise environments. Please provide a 

    comprehensive overview with practical considerations.

    """

    print(f"User Request: {user_request.strip()}")

    print()

    print("=" * 80)

    print()

    try:

        # Execute orchestration with explicit context passing

        final_result = coordinator.orchestrate(

            user_request=user_request,

            research_agent=research_agent,

            analysis_agent=analysis_agent

        )

        print("\n" + "=" * 80)

        print("FINAL RESULT")

        print("=" * 80)

        print()

        print(final_result)

        print()

        print("=" * 80)



    except Exception as e:

        logger.error(f"Orchestration failed: {str(e)}")

        raise


if __name__ == "__main__":
    main()

