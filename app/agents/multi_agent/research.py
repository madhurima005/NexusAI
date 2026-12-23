import logging

from langchain_core.runnables import RunnableConfig

from app.core.config import settings

from app.agents.multi_agent.state import (
    MultiAgentState
)

from app.agents.multi_agent.research_planner import (
    generate_research_plan
)

from app.agents.multi_agent.research_executor import (
    execute_research_queries,
    get_research_config
)

from app.agents.multi_agent.evidence_manager import (
    merge_evidence
)


logger = logging.getLogger(__name__)

def get_research_budget(
    state: MultiAgentState
) -> tuple[int, int]:

    previous_queries = state.get(
        "research_queries", []
    )

    existing_evidence = state.get(
        "evidence", []
    )

    research_attempts = state.get(
        "research_attempts", 0
    )

    query_limit = settings.MAX_RESEARCH_QUERIES

    evidence_limit = settings.MAX_AGENT_EVIDENCE

    if research_attempts == 0:

        query_limit = min(
            query_limit,
            settings.MAX_INITIAL_RESEARCH_QUERIES
        )

        evidence_limit = min(
            evidence_limit,
            settings.MAX_INITIAL_AGENT_EVIDENCE
        )

    remaining_queries = max(
        0,
        query_limit - len(previous_queries)
    )

    remaining_evidence = max(
        0,
        evidence_limit - len(existing_evidence)
    )

    return remaining_queries, remaining_evidence

def determine_research_status(
    result,
    evidence: list[dict]
) -> str:

    if not result.attempted_queries:

        return "no_new_queries"

    if not result.successful_queries:

        return "failed"

    if result.failed_queries:

        return "partial"

    if not evidence:

        return "no_evidence"

    return "completed"

def research_node(
    state: MultiAgentState,
    config: RunnableConfig
) -> dict:

    # Validate application-controlled configuration
    get_research_config(config)

    previous_queries = state.get(
        "research_queries", []
    )

    existing_evidence = state.get(
        "evidence", []
    )

    research_attempts = state.get(
        "research_attempts", 0
    )

    completed_agents = state.get(
        "completed_agents", []
    )

    remaining_queries, remaining_evidence = (
        get_research_budget(state)
    )

    base_updates = {

        "research_attempts": research_attempts + 1,

        "completed_agents": list(
            dict.fromkeys(
                completed_agents + ["research"]
            )
        ),

        # Research invalidates downstream findings
        "analysis": None,

        "verification": None,

        "analysis_status": "pending",

        "analysis_error": ""
    }

    # Check execution budget

    if (
        remaining_queries <= 0
        or remaining_evidence <= 0
    ):

        return {

            **base_updates,

            "research_status": "budget_exhausted"
        }

    # Generate research plan

    queries = generate_research_plan(state)

    queries = queries[:remaining_queries]

    if not queries:

        return {

            **base_updates,

            "research_status": "no_new_queries"
        }

    # Execute workspace-scoped retrieval

    result = execute_research_queries(
        queries=queries,
        config=config
    )

    # Merge existing and newly retrieved evidence

    evidence_limit = (
        len(existing_evidence)
        + remaining_evidence
    )

    merged_evidence = merge_evidence(

        existing_evidence=existing_evidence,

        result_groups=result.result_groups,

        max_evidence=evidence_limit
    )

    research_status = determine_research_status(
        result,
        merged_evidence
    )

    logger.info(

        "Research completed: "
        "status=%s attempted=%s successful=%s "
        "failed=%s evidence=%s",

        research_status,

        len(result.attempted_queries),

        len(result.successful_queries),

        len(result.failed_queries),

        len(merged_evidence)
    )

    return {

        **base_updates,

        "research_queries": (
            previous_queries
            + result.attempted_queries
        ),

        "successful_research_queries": (
            state.get(
                "successful_research_queries", []
            )
            + result.successful_queries
        ),

        "failed_research_queries": (
            state.get(
                "failed_research_queries", []
            )
            + result.failed_queries
        ),

        "evidence": merged_evidence,

        "research_status": research_status,

        "verification_status": "pending",

        "verification_error": ""
    }

