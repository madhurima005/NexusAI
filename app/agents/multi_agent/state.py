from typing import Annotated, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

from app.agents.multi_agent.schemas import (
    AgentName,
    TaskType
)


class MultiAgentState(TypedDict, total=False):

    # Conversation history
    messages: Annotated[
        list[BaseMessage],
        add_messages
    ]

    # Current request
    user_query: str
    task_type: TaskType

    # Supervisor
    next_agent: AgentName
    instructions: str
    decision_summary: str

    # Research
    research_queries: list[str]
    research_attempts: int
    evidence: list[dict]

    # Analysis
    analysis: dict | None

    # Verification
    verification: dict | None

    # Final response
    final_answer: str
    termination_reason: str

    # Execution tracking
    step_count: int
    revision_count: int
    completed_agents: list[str]
    revision_feedback: str

        # Research execution tracking
    research_status: str

    successful_research_queries: list[str]

    failed_research_queries: list[str]

    analysis_status: str

    analysis_attempts: int

    analysis_error: str

    verification_status: str

    verification_attempts: int

    verification_error: str