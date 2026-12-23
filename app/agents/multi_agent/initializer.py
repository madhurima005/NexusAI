from langchain_core.messages import HumanMessage

from app.agents.multi_agent.state import (
    MultiAgentState
)


def initialize_task(
    state: MultiAgentState
):

    messages = state.get("messages", [])

    if not messages:
        raise ValueError("No messages found.")

    latest_message = messages[-1]

    if not isinstance(
        latest_message,
        HumanMessage
    ):
        raise ValueError(
            "Expected a new human message."
        )

    if not isinstance(
        latest_message.content,
        str
    ):
        raise ValueError(
            "Expected a text message."
        )

    query = latest_message.content.strip()

    if not query:
        raise ValueError(
            "User query cannot be empty."
        )

    return {
        "user_query": query,

        "task_type": "general",

        "next_agent": "research",

        "instructions": "",

        "decision_summary": "",

        "research_queries": [],

        "evidence": [],

        "analysis": None,

        "verification": None,

        "final_answer": "",

        "step_count": 0,

        "revision_count": 0,

        "completed_agents": [],

        "termination_reason": "",

        "research_attempts": 0,

        "revision_feedback": "",

        "research_status": "pending",

        "successful_research_queries": [],

        "failed_research_queries": [],
        "analysis_status": "pending",

        "analysis_attempts": 0,

        "analysis_error": "",

        "verification_status": "pending",

        "verification_attempts": 0,

        "verification_error": ""
    }