def reciprocal_rank_fusion(
    dense_results,
    sparse_results,
    rrf_constant: int = 60,
    dense_weight: float = 0.5,
    sparse_weight: float = 0.5
):

    if rrf_constant <= 0:
        raise ValueError("Invalid RRF constant.")

    if (
        dense_weight < 0
        or sparse_weight < 0
        or dense_weight + sparse_weight <= 0
    ):
        raise ValueError("Invalid retrieval weights.")

    fused_results = {}

    retrieval_sources = [
        (dense_results, dense_weight),
        (sparse_results, sparse_weight)
    ]

    for results, weight in retrieval_sources:

        if weight == 0:
            continue

        seen = set()

        for rank, (document, _) in enumerate(
            results,
            start=1
        ):

            vector_id = document.metadata.get(
                "vector_id"
            )

            if not vector_id or vector_id in seen:
                continue

            seen.add(vector_id)

            if vector_id not in fused_results:

                fused_results[vector_id] = {
                    "document": document,
                    "score": 0.0
                }

            fused_results[vector_id]["score"] += (
                weight / (rrf_constant + rank)
            )

    ranked_results = sorted(
        fused_results.values(),
        key=lambda item: item["score"],
        reverse=True
    )

    return [
        (item["document"], item["score"])
        for item in ranked_results
    ]