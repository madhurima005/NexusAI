from app.agents.multi_agent.schemas import Evidence

from app.rag.retrieval.types import RetrievedChunk

def create_evidence(
    chunk: RetrievedChunk,
    evidence_id: str
) -> Evidence:

    return Evidence(

        evidence_id=evidence_id,

        source=chunk.source,

        document_id=str(
            chunk.document_id
        ),

        chunk_id=str(
            chunk.chunk_id
        ),

        page_number=chunk.page_number,

        content=chunk.content,

        retrieval_score=chunk.score,

        retrieval_strategy=chunk.strategy
    )

def round_robin_chunks(
    result_groups: list[list[RetrievedChunk]]
) -> list[RetrievedChunk]:

    if not result_groups:
        return []

    ordered_chunks = []

    max_length = max(
        len(group)
        for group in result_groups
    )

    for index in range(max_length):

        for group in result_groups:

            if index < len(group):

                ordered_chunks.append(
                    group[index]
                )

    return ordered_chunks

def merge_evidence(
    existing_evidence: list[dict],
    result_groups: list[list[RetrievedChunk]],
    max_evidence: int
) -> list[dict]:

    if max_evidence <= 0:

        raise ValueError(
            "Evidence limit must be positive."
        )

    merged = [
        Evidence.model_validate(item)
        for item in existing_evidence
    ]

    if len(merged) > max_evidence:

        raise ValueError(
            "Existing evidence exceeds the limit."
        )

    seen_chunks = {
        item.chunk_id
        for item in merged
    }

    used_ids = {
        item.evidence_id
        for item in merged
    }

    next_id = 1

    ordered_chunks = round_robin_chunks(
        result_groups
    )

    for chunk in ordered_chunks:

        if len(merged) >= max_evidence:
            break

        chunk_id = str(chunk.chunk_id)

        if chunk_id in seen_chunks:
            continue

        while f"E{next_id}" in used_ids:

            next_id += 1

        evidence_id = f"E{next_id}"

        evidence = create_evidence(
            chunk=chunk,
            evidence_id=evidence_id
        )

        merged.append(evidence)

        seen_chunks.add(chunk_id)

        used_ids.add(evidence_id)

        next_id += 1

    return [
        item.model_dump(mode="json")
        for item in merged
    ]

