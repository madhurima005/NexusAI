import logging

from langchain_core.messages import AIMessage

from app.agents.multi_agent.state import (
    MultiAgentState
)

from app.agents.multi_agent.schemas import (
    AnalysisResult,
    VerificationResult
)

from app.agents.multi_agent.claim_validator import (
    validate_analysis
)

from app.agents.multi_agent.citation_formatter import (
    build_evidence_map,
    format_citations
)


logger = logging.getLogger(__name__)

FALLBACK_RESPONSES = {

    "insufficient_evidence": (
        "I could not find sufficient evidence "
        "in the indexed documents to answer "
        "your question reliably."
    ),

    "retrieval_failed": (
        "Document retrieval failed. "
        "Please try again."
    ),

    "retrieval_incomplete": (
        "Some document searches failed, and "
        "insufficient evidence was retrieved."
    ),

    "research_budget_exhausted": (
        "The research budget was exhausted "
        "before sufficient evidence was collected."
    ),

    "research_plan_exhausted": (
        "No additional research queries "
        "were available."
    ),

    "analysis_failed": (
        "I could not complete the evidence analysis."
    ),

    "verification_failed": (
        "I could not verify the generated findings."
    ),

    "revision_limit_reached": (
        "The findings could not be verified "
        "within the allowed revision attempts."
    ),

    "step_limit_reached": (
        "The workflow reached its execution limit "
        "before producing a verified answer."
    )
}


def get_fallback_response(reason: str) -> str:

    return FALLBACK_RESPONSES.get(

        reason,

        "I could not produce a verified answer "
        "to your question."
    )

def format_verified_answer(
    state: MultiAgentState
) -> str:

    analysis = AnalysisResult.model_validate(
        state["analysis"]
    )

    verification = VerificationResult.model_validate(
        state["verification"]
    )

    if not verification.approved:

        raise ValueError(
            "Analysis has not been approved."
        )

    if not analysis.claims:

        raise ValueError(
            "No verified claims available."
        )

    evidence = state.get("evidence", [])

    validation = validate_analysis(
        analysis,
        evidence
    )

    if not validation.valid:

        raise ValueError(
            "Final citation validation failed."
        )

    assessments = verification.claim_assessments

    expected_indexes = set(
        range(1, len(analysis.claims) + 1)
    )

    actual_indexes = {
        item.claim_index for item in assessments
    }

    if (
        actual_indexes != expected_indexes
        or len(assessments) != len(expected_indexes)
        or any(
            item.verdict != "supported"
            for item in assessments
        )
    ):

        raise ValueError(
            "Incomplete or unsupported verification."
        )

    evidence_map = build_evidence_map(evidence)

    lines = ["## Findings", ""]

    for claim in analysis.claims:

        citations = format_citations(

            claim.evidence_ids,

            evidence_map
        )

        lines.append(
            f"- {claim.statement} {citations}"
        )

    if analysis.conflicts:

        conflict_assessments = (
            verification.conflict_assessments
        )

        expected_conflicts = set(
            range(1, len(analysis.conflicts) + 1)
        )

        actual_conflicts = {
            item.conflict_index
            for item in conflict_assessments
        }

        if (
            actual_conflicts != expected_conflicts
            or len(conflict_assessments)
            != len(expected_conflicts)
            or any(
                not item.valid
                for item in conflict_assessments
            )
        ):

            raise ValueError(
                "Unverified evidence conflicts."
            )

        lines.extend([
            "",
            "## Conflicting evidence",
            ""
        ])

        for conflict in analysis.conflicts:

            citations = format_citations(

                conflict.evidence_ids,

                evidence_map
            )

            lines.append(
                f"- {conflict.description} {citations}"
            )

    if not analysis.sufficient_evidence:

        lines.extend([

            "",

            "## Limitations",

            "",

            "The verified findings may not "
            "fully answer your question."
        ])

    if state.get("failed_research_queries"):

        lines.extend([

            "",

            "Some document searches failed, "
            "so the retrieved evidence may be incomplete."
        ])

    return "\n".join(lines)
def finalizer_node(
    state: MultiAgentState
) -> dict:

    reason = state.get(
        "termination_reason",
        "workflow_terminated"
    )

    verification = state.get("verification")

    try:

        if (

            reason == "verified"

            and state.get("analysis_status") == "completed"

            and state.get("verification_status") == "approved"

            and verification

            and verification.get("approved")

            and state.get("analysis") is not None
        ):

            final_answer = format_verified_answer(
                state
            )

        else:

            final_answer = get_fallback_response(
                reason
            )

    except Exception:

        logger.exception(
            "Final answer formatting failed."
        )

        reason = "finalization_failed"

        final_answer = (
            "I could not safely format "
            "the verified findings."
        )

    return {

        "final_answer": final_answer,

        "termination_reason": reason,

        "messages": [

            AIMessage(
                content=final_answer
            )
        ],

        "completed_agents": list(

            dict.fromkeys(

                state.get("completed_agents", [])

                + ["finalizer"]
            )
        )
    }