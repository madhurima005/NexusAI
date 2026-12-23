from app.rag.retrieval.types import RetrievedChunk


def format_retrieved_evidence(
    chunks: list[RetrievedChunk]
) -> str:

    if not chunks:

        return (
            "No sufficiently relevant evidence "
            "was found in this workspace."
        )

    evidence = []

    for index, chunk in enumerate(
        chunks,
        start=1
    ):

        evidence.append(

            f"Evidence {index}\n"

            f"Source: {chunk.source}\n"

            f"Page: {chunk.page_number}\n"

            f"Document ID: {chunk.document_id}\n"

            f"Chunk ID: {chunk.chunk_id}\n"

            f"Content:\n{chunk.content}"
        )

    return "\n\n".join(evidence)