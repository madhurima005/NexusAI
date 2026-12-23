from app.core.config import settings

from app.agents.multi_agent.state import (
    MultiAgentState
)


def get_allowed_agents(
    state: MultiAgentState
) -> list[str]:

    step_count = state.get("step_count", 0)

    revision_count = state.get("revision_count", 0)

    research_attempts = state.get(
        "research_attempts", 0
    )

    evidence = state.get("evidence", [])

    analysis = state.get("analysis")

    verification = state.get("verification")

    if state.get("analysis_status") == "failed":

        return ["finish"]

    if state.get("verification_status") == "failed":

        return ["finish"]

    if verification and verification.get("approved"):

        return ["finish"]

    if step_count >= settings.MAX_AGENT_STEPS:

        return ["finish"]

    if research_attempts == 0:

        return ["research"]

    if not evidence:

        return ["finish"]

    if analysis is None:

        return ["analysis"]

    if verification is None:

        return ["verification"]

    if not verification.get("approved"):

        if revision_count >= settings.MAX_AGENT_REVISIONS:

            return ["finish"]

        allowed_agents = ["analysis"]

        remaining_queries = (
            settings.MAX_RESEARCH_QUERIES
            - len(state.get("research_queries", []))
        )

        remaining_evidence = (
            settings.MAX_AGENT_EVIDENCE
            - len(evidence)
        )

        if (
            remaining_queries > 0
            and remaining_evidence > 0
        ):

            allowed_agents.insert(0, "research")

        return allowed_agents

    return ["finish"]

def route_supervisor(
    state: MultiAgentState
) -> str:

    return state["next_agent"]