from langchain_community.vectorstores import FAISS


def retrieve_dense_candidates(
    vector_store: FAISS,
    query: str,
    candidate_k: int,
    max_distance: float
):

    if not query.strip():
        return []

    if candidate_k <= 0:
        raise ValueError(
            "candidate_k must be positive."
        )

    if max_distance < 0:
        raise ValueError(
            "max_distance cannot be negative."
        )

    if vector_store.index.ntotal == 0:
        return []

    results = vector_store.similarity_search_with_score(
        query=query,
        k=min(
            candidate_k,
            vector_store.index.ntotal
        )
    )

    relevant_results = [

        (document, float(score))

        for document, score in results

        if score <= max_distance
    ]

    relevant_results.sort(
        key=lambda item: item[1]
    )

    return relevant_results