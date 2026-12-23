from functools import lru_cache

from dotenv import load_dotenv

from langchain_google_genai import (
    GoogleGenerativeAIEmbeddings
)

from app.core.config import settings


load_dotenv()


@lru_cache(maxsize=1)
def get_embeddings():

    return GoogleGenerativeAIEmbeddings(
        model=settings.EMBEDDING_MODEL
    )


def embed_documents(
    texts: list[str]
) -> list[list[float]]:

    if not texts:

        return []

    embeddings = get_embeddings()

    return embeddings.embed_documents(texts)


def embed_query(
    query: str
) -> list[float]:

    if not query.strip():

        raise ValueError(
            "Query cannot be empty."
        )

    embeddings = get_embeddings()

    return embeddings.embed_query(query)