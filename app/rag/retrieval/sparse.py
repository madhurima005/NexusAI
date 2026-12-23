import re
import unicodedata
import numpy as np

from rank_bm25 import BM25Okapi

from langchain_community.vectorstores import FAISS

from langchain_core.documents import Document


def tokenize_text(text: str) -> list[str]:

    normalized_text = unicodedata.normalize(
        "NFKC",
        text
    ).lower()

    return re.findall(
        r"\b\w+\b",
        normalized_text
    )


def get_indexed_documents(
    vector_store: FAISS
) -> list[Document]:

    documents = []

    for index in sorted(
        vector_store.index_to_docstore_id
    ):

        vector_id = (
            vector_store.index_to_docstore_id[index]
        )

        document = vector_store.docstore.search(
            vector_id
        )

        if isinstance(document, Document):
            documents.append(document)

    return documents


def retrieve_sparse_candidates(
    documents: list[Document],
    query: str,
    candidate_k: int
):

    if candidate_k <= 0:
        raise ValueError("Invalid candidate limit.")

    if not documents:
        return []

    query_tokens = tokenize_text(query)

    if not query_tokens:
        return []

    tokenized_corpus = [
        tokenize_text(document.page_content)
        for document in documents
    ]

    if not any(tokenized_corpus):
        return []

    bm25 = BM25Okapi(
        tokenized_corpus,
        k1=1.5,
        b=0.75
    )

    scores = bm25.get_scores(query_tokens)

    ranked_indices = np.argsort(-scores)

    results = []

    for index in ranked_indices:

        score = float(scores[index])

        if score <= 0:
            continue

        results.append(
            (documents[index], score)
        )

        if len(results) >= candidate_k:
            break

    return results