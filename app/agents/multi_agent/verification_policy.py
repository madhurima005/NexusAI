from app.agents.multi_agent.schemas import (
    ClaimAssessment
)
from app.agents.multi_agent.schemas import (
    AnalysisResult,
    VerificationAssessment
)

from app.agents.multi_agent.schemas import (
    VerificationResult
)

from app.agents.multi_agent.claim_validator import (
    validate_analysis
)

VERDICT_WEIGHTS = {

    "supported": 1.0,

    "partially_supported": 0.5,

    "unsupported": 0.0,

    "contradicted": 0.0
}


def calculate_groundedness(
    assessments: list[ClaimAssessment]
) -> float:

    if not assessments:

        return 0.0

    total_score = sum(

        VERDICT_WEIGHTS[item.verdict]

        for item in assessments
    )

    return round(
        total_score / len(assessments),
        4
    )

def validate_assessment(
    analysis: AnalysisResult,
    assessment: VerificationAssessment
) -> list[str]:

    errors = []

    expected_claims = set(
        range(1, len(analysis.claims) + 1)
    )

    actual_claims = [

        item.claim_index

        for item in assessment.claim_assessments
    ]

    if (
        set(actual_claims) != expected_claims
        or len(actual_claims) != len(expected_claims)
    ):

        errors.append(
            "Missing, duplicate or invalid claim indexes."
        )

    expected_conflicts = set(
        range(1, len(analysis.conflicts) + 1)
    )

    actual_conflicts = [

        item.conflict_index

        for item in assessment.conflict_assessments
    ]

    if (
        set(actual_conflicts) != expected_conflicts
        or len(actual_conflicts) != len(expected_conflicts)
    ):

        errors.append(
            "Missing, duplicate or invalid conflict indexes."
        )

    for item in assessment.claim_assessments:

        if item.claim_index not in expected_claims:

            continue

        claim = analysis.claims[
            item.claim_index - 1
        ]

        cited_ids = set(claim.evidence_ids)

        supporting_ids = set(
            item.supporting_evidence_ids
        )

        if not supporting_ids.issubset(cited_ids):

            errors.append(
                f"Claim {item.claim_index}: "
                "Verifier referenced uncited evidence."
            )

        if (
            item.verdict == "supported"
            and not supporting_ids
        ):

            errors.append(
                f"Claim {item.claim_index}: "
                "Supported verdict without evidence."
            )

    return errors

def build_verification_result(
    analysis: AnalysisResult,
    assessment: VerificationAssessment,
    evidence: list[dict]
) -> VerificationResult:

    assessment_errors = validate_assessment(
        analysis,
        assessment
    )

    if assessment_errors:

        raise ValueError(
            "; ".join(assessment_errors)
        )

    citation_validation = validate_analysis(
        analysis,
        evidence
    )

    unsupported_claims = [

        analysis.claims[
            item.claim_index - 1
        ].statement

        for item in assessment.claim_assessments

        if item.verdict != "supported"
    ]

    invalid_conflicts = [

        analysis.conflicts[
            item.conflict_index - 1
        ].description

        for item in assessment.conflict_assessments

        if not item.valid
    ]

    groundedness_score = calculate_groundedness(
        assessment.claim_assessments
    )

    approved = (

        citation_validation.valid

        and bool(analysis.claims)

        and not unsupported_claims

        and not invalid_conflicts

        and assessment.summary_grounded
    )

    feedback_parts = []

    if assessment.feedback.strip():

        feedback_parts.append(
            assessment.feedback.strip()
        )

    if unsupported_claims:

        feedback_parts.append(
            "Revise or remove unsupported claims: "
            + "; ".join(unsupported_claims)
        )

    if invalid_conflicts:

        feedback_parts.append(
            "Correct invalid conflicts: "
            + "; ".join(invalid_conflicts)
        )

    if not assessment.summary_grounded:

        feedback_parts.append(
            "Rewrite the summary using supported claims."
        )

    if citation_validation.errors:

        feedback_parts.extend(
            citation_validation.errors
        )

    if not analysis.claims:

        feedback_parts.append(
            "No factual claims are available for approval."
        )

    return VerificationResult(

        approved=approved,

        groundedness_score=groundedness_score,

        unsupported_claims=unsupported_claims,

        invalid_citations=citation_validation.errors,

        feedback="\n".join(feedback_parts),

        claim_assessments=assessment.claim_assessments,

        conflict_assessments=assessment.conflict_assessments,

        summary_grounded=assessment.summary_grounded
    )