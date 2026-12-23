from dataclasses import dataclass, field

from app.agents.multi_agent.schemas import (
    AnalysisResult,
    Evidence
)


@dataclass
class ClaimValidationResult:

    valid: bool = True

    errors: list[str] = field(
        default_factory=list
    )


def validate_analysis(
    analysis: AnalysisResult,
    evidence: list[dict]
) -> ClaimValidationResult:

    evidence_ids = {
        Evidence.model_validate(item).evidence_id
        for item in evidence
    }

    errors = []

    for index, claim in enumerate(
        analysis.claims, start=1
    ):

        if not claim.statement.strip():

            errors.append(
                f"Claim {index} is empty."
            )

        invalid_ids = (
            set(claim.evidence_ids) - evidence_ids
        )

        if invalid_ids:

            errors.append(
                f"Claim {index} contains invalid "
                f"citations: {sorted(invalid_ids)}"
            )

    for index, conflict in enumerate(
        analysis.conflicts, start=1
    ):

        unique_ids = set(conflict.evidence_ids)

        if not conflict.description.strip():

            errors.append(
                f"Conflict {index} is empty."
            )

        if len(unique_ids) < 2:

            errors.append(
                f"Conflict {index} requires "
                "two distinct evidence IDs."
            )

        invalid_ids = unique_ids - evidence_ids

        if invalid_ids:

            errors.append(
                f"Conflict {index} contains invalid "
                f"citations: {sorted(invalid_ids)}"
            )

    if (
        analysis.sufficient_evidence
        and not analysis.claims
    ):

        errors.append(
            "Sufficient evidence declared "
            "without factual claims."
        )

    return ClaimValidationResult(
        valid=not errors,
        errors=errors
    )