import json

from app.agents.multi_agent.state import (
    MultiAgentState
)

from app.agents.multi_agent.schemas import (
    AnalysisResult
)

from app.agents.multi_agent.analysis_context import (
    prepare_analysis_evidence
)


def build_verification_context(
    state: MultiAgentState
) -> str:

    if state.get("analysis") is None:

        raise ValueError(
            "No analysis available for verification."
        )

    analysis = AnalysisResult.model_validate(
        state["analysis"]
    )

    evidence = prepare_analysis_evidence(
        state.get("evidence", [])
    )

    claims = [

        {
            "claim_index": index,
            "statement": claim.statement,
            "evidence_ids": claim.evidence_ids
        }

        for index, claim in enumerate(
            analysis.claims,
            start=1
        )
    ]

    conflicts = [

        {
            "conflict_index": index,
            "description": conflict.description,
            "evidence_ids": conflict.evidence_ids
        }

        for index, conflict in enumerate(
            analysis.conflicts,
            start=1
        )
    ]

    context = {

        "user_query": state["user_query"],

        "summary": analysis.summary,

        "claims": claims,

        "conflicts": conflicts,

        "limitations": analysis.limitations,

        "sufficient_evidence": (
            analysis.sufficient_evidence
        ),

        "evidence": evidence
    }

    return json.dumps(
        context,
        ensure_ascii=False,
        indent=2
    )