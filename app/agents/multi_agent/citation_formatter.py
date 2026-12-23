from app.agents.multi_agent.schemas import (
    Evidence
)


def build_evidence_map(
    evidence: list[dict]
) -> dict[str, Evidence]:

    evidence_map = {}

    for item in evidence:

        validated = Evidence.model_validate(item)

        if validated.evidence_id in evidence_map:

            raise ValueError(
                "Duplicate evidence ID."
            )

        evidence_map[
            validated.evidence_id
        ] = validated

    return evidence_map


def format_citations(
    evidence_ids: list[str],
    evidence_map: dict[str, Evidence]
) -> str:

    citations = []

    for evidence_id in dict.fromkeys(evidence_ids):

        if evidence_id not in evidence_map:

            raise ValueError(
                f"Unknown evidence ID: {evidence_id}"
            )

        evidence = evidence_map[evidence_id]

        citation = (
            f"[{evidence.source}, "
            f"p. {evidence.page_number}]"
        )

        if citation not in citations:

            citations.append(citation)

    return " ".join(citations)