import json
import logging

from functools import lru_cache

from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)

from app.agents.llm import get_llm

from app.agents.multi_agent.state import (
    MultiAgentState
)

from app.agents.multi_agent.schemas import (
    SupervisorDecision
)

from app.agents.multi_agent.prompts import (
    SUPERVISOR_PROMPT
)

from app.agents.multi_agent.routing import (
    get_allowed_agents
)

from app.core.config import settings


logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_supervisor_llm():

    return get_llm().with_structured_output(
        SupervisorDecision
    )
def build_supervisor_context(
    state: MultiAgentState,
    allowed_agents: list[str]
) -> str:

    context = {

        "user_query": state["user_query"],

        "task_type": state.get("task_type"),

        "completed_agents": state.get(
            "completed_agents", []
        ),

        "research_queries": state.get(
            "research_queries", []
        ),

        "research_attempts": state.get(
            "research_attempts", 0
        ),

        "evidence_count": len(
            state.get("evidence", [])
        ),

        "analysis_available": (
            state.get("analysis") is not None
        ),

        "verification": state.get(
            "verification"
        ),

        "step_count": state.get(
            "step_count", 0
        ),

        "revision_count": state.get(
            "revision_count", 0
        ),

        "max_steps": settings.MAX_AGENT_STEPS,

        "max_revisions": settings.MAX_AGENT_REVISIONS,

        "allowed_agents": allowed_agents,

        "research_status": state.get(
            "research_status", "pending"
        ),

        "failed_research_queries": state.get(
            "failed_research_queries", []
        ),

        "remaining_research_queries": max(
            0,
            settings.MAX_RESEARCH_QUERIES
            - len(state.get("research_queries", []))
        ),

        "remaining_evidence_capacity": max(
            0,
            settings.MAX_AGENT_EVIDENCE
            - len(state.get("evidence", []))
        ),

        "analysis_status": state.get(
            "analysis_status", "pending"
        ),

        "analysis_attempts": state.get(
            "analysis_attempts", 0
        ),

        "analysis_error": state.get(
            "analysis_error", ""
        ),
        "verification_status": state.get(
            "verification_status", "pending"
        ),

        "verification_attempts": state.get(
            "verification_attempts", 0
        ),

        "verification_error": state.get(
            "verification_error", ""
        )
    }

    return json.dumps(
        context,
        ensure_ascii=False,
        indent=2
    )
def get_termination_reason(
    state: MultiAgentState
) -> str:
    if state.get("analysis_status") == "failed":

        return "analysis_failed"
    verification = state.get("verification")

    if state.get("verification_status") == "failed":
        return "verification_failed"
    
    if verification and verification.get("approved"):

        return "verified"

    if state.get("step_count", 0) >= settings.MAX_AGENT_STEPS:

        return "step_limit_reached"

    if state.get("revision_count", 0) >= settings.MAX_AGENT_REVISIONS:

        return "revision_limit_reached"

    if not state.get("evidence"):

        research_status = state.get(
            "research_status"
        )

        if research_status == "failed":

            return "retrieval_failed"

        if research_status == "partial":

            return "retrieval_incomplete"

        if research_status == "budget_exhausted":

            return "research_budget_exhausted"

        if research_status == "no_new_queries":

            return "research_plan_exhausted"

        return "insufficient_evidence"

    return "workflow_terminated"

def supervisor_node(
    state: MultiAgentState
) -> dict:

    allowed_agents = get_allowed_agents(state)

    if allowed_agents == ["finish"]:

        return {

            "next_agent": "finish",

            "instructions": "",

            "termination_reason": (
                get_termination_reason(state)
            ),

            "decision_summary": (
                "Workflow termination policy applied."
            )
        }

    context = build_supervisor_context(
        state,
        allowed_agents
    )

    messages = [

        SystemMessage(
            content=SUPERVISOR_PROMPT
        ),

        HumanMessage(
            content=context
        )
    ]

    try:

        decision = get_supervisor_llm().invoke(
            messages
        )

        if not isinstance(
            decision,
            SupervisorDecision
        ):

            raise ValueError(
                "Invalid supervisor output."
            )

        next_agent = decision.next_agent

        instructions = decision.instructions

        task_type = decision.task_type

        decision_summary = (
            decision.decision_summary
        )

    except Exception:

        logger.exception(
            "Supervisor model execution failed."
        )

        next_agent = allowed_agents[0]

        instructions = (
            f"Perform the {next_agent} task "
            "using the current workflow state."
        )

        task_type = state.get(
            "task_type", "general"
        )

        decision_summary = (
            "Deterministic fallback applied."
        )

    # Validate the LLM's routing decision

    if next_agent not in allowed_agents:

        logger.warning(
            "Invalid supervisor route: %s",
            next_agent
        )

        next_agent = allowed_agents[0]

        instructions = (
            f"Perform the {next_agent} task "
            "using the current workflow state."
        )

        decision_summary = (
            "Invalid routing decision overridden."
        )

    revision_count = state.get( "revision_count", 0)

    verification = state.get("verification")

    is_revision = (

        verification is not None

        and not verification.get("approved")

        and next_agent in [
            "research",
            "analysis"
        ]
    )

    if is_revision:

        revision_count += 1

    updates = {

        "next_agent": next_agent,

        "task_type": task_type,

        "instructions": instructions,

        "decision_summary": decision_summary,

        "step_count": (
            state.get("step_count", 0) + 1
        ),

        "revision_count": revision_count
    }

    if is_revision:

        updates["revision_feedback"] = verification.get(
            "feedback", ""
        )

        updates["verification"] = None

        updates["verification_status"] = "pending"

        updates["verification_error"] = ""

        updates["analysis_status"] = "pending"

        updates["analysis_error"] = ""

        if next_agent == "research":

            updates["analysis"] = None

    logger.info(

        "Supervisor route=%s steps=%s revisions=%s",

        next_agent,

        updates["step_count"],

        updates["revision_count"]
    )

    return updates