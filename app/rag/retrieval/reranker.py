from functools import lru_cache

from app.core.config import settings


@lru_cache(maxsize=1)
def get_reranker():

    if not settings.ENABLE_RERANKER:
        raise RuntimeError(
            "Reranking is disabled."
        )

    # Lazy import
    from sentence_transformers import CrossEncoder

    return CrossEncoder(
        settings.RERANK_MODEL,
        max_length=512,
        device="cpu"
    )


def rerank_candidates(
    query: str,
    candidates,
    max_chunks: int,
    min_score: float | None = None
):

    if not settings.ENABLE_RERANKER:
        raise RuntimeError(
            "Reranking is disabled."
        )

    if not candidates:
        return []

    if max_chunks <= 0:
        raise ValueError(
            "Invalid context limit."
        )

    # Lazy import
    from torch import nn

    reranker = get_reranker()

    pairs = [
        (query, document.page_content)
        for document, _ in candidates
    ]

    scores = reranker.predict(
        pairs,
        batch_size=settings.RERANK_BATCH_SIZE,
        activation_fn=nn.Identity(),
        show_progress_bar=False
    )

    results = []

    for (document, _), score in zip(
        candidates,
        scores
    ):

        score = float(score)

        if min_score is not None and score < min_score:
            continue

        results.append(
            (document, score)
        )

    results.sort(
        key=lambda item: item[1],
        reverse=True
    )

    return results[:max_chunks]