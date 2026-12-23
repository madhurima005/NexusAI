import json
import logging

from functools import lru_cache

from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)

from app.agents.llm import get_llm

from app.agents.multi_agent.schemas import (
    ResearchPlan,
    ResearchQuery
)

from app.agents.multi_agent.state import (
    MultiAgentState
)

from app.agents.multi_agent.prompts import (
    RESEARCH_PLANNER_PROMPT
)

from app.core.config import settings

logger = logging.getLogger(__name__)

@lru_cache(maxsize=1)
def get_research_planner_llm():

    return get_llm().with_structured_output(
        ResearchPlan
    )

def build_research_context(
    state: MultiAgentState,
    remaining_queries: int
) -> str:

    context = {

        "user_query": state["user_query"],

        "supervisor_instructions": state.get(
            "instructions", ""
        ),

        "task_type": state.get(
            "task_type", "general"
        ),

        "previous_queries": state.get(
            "research_queries", []
        ),

        "revision_feedback": state.get(
            "revision_feedback", ""
        ),

        "evidence_count": len(
            state.get("evidence", [])
        ),

        "remaining_query_budget": remaining_queries
    }

    return json.dumps(
        context,
        ensure_ascii=False,
        indent=2
    )
def normalize_query(query: str) -> str:

    return " ".join(
        query.casefold().split()
    )

def filter_research_queries(
    queries: list[ResearchQuery],
    previous_queries: list[str],
    limit: int
) -> list[ResearchQuery]:

    if limit <= 0:
        return []

    seen = {
        normalize_query(query)
        for query in previous_queries
    }

    accepted = []

    for item in queries:

        query = item.query.strip()

        if not query:
            continue

        normalized = normalize_query(query)

        if normalized in seen:
            continue

        accepted.append(
            ResearchQuery(
                query=query,
                purpose=item.purpose
            )
        )

        seen.add(normalized)

        if len(accepted) >= limit:
            break

    return accepted

def generate_research_plan(
    state: MultiAgentState,
    planner=None
) -> list[ResearchQuery]:

    previous_queries = state.get(
        "research_queries", []
    )

    remaining_queries = min(
        5,
        settings.MAX_RESEARCH_QUERIES
        - len(previous_queries)
    )
    if state.get("research_attempts", 0) == 0:
    
        remaining_queries = min(
            remaining_queries,
            settings.MAX_INITIAL_RESEARCH_QUERIES
        )
    if remaining_queries <= 0:

        logger.info(
            "Research query budget exhausted."
        )

        return []
    
    context = build_research_context(
        state,
        remaining_queries
    )

    messages = [

        SystemMessage(
            content=RESEARCH_PLANNER_PROMPT
        ),

        HumanMessage(
            content=context
        )
    ]

    try:

        model = (
            planner
            if planner is not None
            else get_research_planner_llm()
        )

        plan = model.invoke(messages)

        if not isinstance(plan, ResearchPlan):

            raise ValueError(
                "Invalid research plan."
            )

        queries = filter_research_queries(
            queries=plan.queries,
            previous_queries=previous_queries,
            limit=remaining_queries
        )

        if queries:

            return queries

    except Exception:

        logger.exception(
            "Research planning failed."
        )

    # Deterministic fallback

    original_query = state["user_query"].strip()

    if not original_query:

        return []

    fallback = ResearchQuery(
        query=original_query[:500],
        purpose="Retrieve evidence for the original question"
    )

    return filter_research_queries(
        queries=[fallback],
        previous_queries=previous_queries,
        limit=remaining_queries
    )