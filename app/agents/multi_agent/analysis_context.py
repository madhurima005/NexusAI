import json

from app.agents.multi_agent.state import (
    MultiAgentState
)

from app.agents.multi_agent.schemas import (
    Evidence
)

def prepare_analysis_evidence(
    evidence: list[dict]
) -> list[dict]:

    prepared = []

    seen_ids = set()

    for item in evidence:

        validated = Evidence.model_validate(
            item
        )

        if validated.evidence_id in seen_ids:

            raise ValueError(
                "Duplicate evidence ID detected."
            )

        prepared.append({

            "evidence_id": validated.evidence_id,

            "source": validated.source,

            "page_number": validated.page_number,

            "content": validated.content
        })

        seen_ids.add(
            validated.evidence_id
        )

    return prepared

def build_analysis_context(
    state: MultiAgentState
) -> str:

    evidence = prepare_analysis_evidence(
        state.get("evidence", [])
    )

    context = {

        "user_query": state["user_query"],

        "task_type": state.get(
            "task_type", "general"
        ),

        "supervisor_instructions": state.get(
            "instructions", ""
        ),

        "research_status": state.get(
            "research_status", "pending"
        ),

        "failed_research_queries": state.get(
            "failed_research_queries", []
        ),

        "revision_feedback": state.get(
            "revision_feedback", ""
        ),

        "previous_analysis": state.get(
            "analysis"
        ),

        "evidence_count": len(evidence),

        "evidence": evidence
    }

    return json.dumps(

        context,

        ensure_ascii=False,

        indent=2
    )

