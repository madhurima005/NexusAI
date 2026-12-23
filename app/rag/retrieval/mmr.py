import numpy as np

from langchain_community.vectorstores import FAISS

from langchain_community.vectorstores.utils import (
    maximal_marginal_relevance
)


def retrieve_mmr_candidates(
    vector_store: FAISS,
    query: str,
    candidate_k: int,
    max_chunks: int,
    max_distance: float,
    lambda_mult: float = 0.70
):

    if not query.strip():
        return []

    if not 0 <= lambda_mult <= 1:
        raise ValueError("Invalid MMR lambda.")

    if candidate_k <= 0 or max_chunks <= 0:
        raise ValueError("Invalid retrieval limits.")

    if vector_store.index.ntotal == 0:
        return []

    query_embedding = np.array(
        vector_store.embedding_function.embed_query(query),
        dtype=np.float32
    )

    distances, indices = vector_store.index.search(
        query_embedding.reshape(1, -1),
        min(candidate_k, vector_store.index.ntotal)
    )

    documents = []
    vectors = []
    scores = []

    for distance, index in zip(
        distances[0],
        indices[0]
    ):

        if index == -1:
            continue

        if distance > max_distance:
            continue

        vector_id = (
            vector_store.index_to_docstore_id[int(index)]
        )

        document = vector_store.docstore.search(
            vector_id
        )

        documents.append(document)

        vectors.append(
            vector_store.index.reconstruct(int(index))
        )

        scores.append(float(distance))

    if not documents:
        return []

    selected_indices = maximal_marginal_relevance(
        query_embedding=query_embedding,
        embedding_list=vectors,
        lambda_mult=lambda_mult,
        k=min(max_chunks, len(documents))
    )

    return [
        (documents[index], scores[index])
        for index in selected_indices
    ]