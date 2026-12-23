import uuid

from dataclasses import dataclass
from enum import Enum


class RetrievalStrategy(str, Enum):

    DENSE = "dense"

    MMR = "mmr"

    BM25 = "bm25"

    HYBRID = "hybrid"

    RERANKED = "reranked"

@dataclass(frozen=True)
class RetrievedChunk:

    chunk_id: uuid.UUID

    workspace_id: uuid.UUID

    document_id: uuid.UUID

    vector_id: str

    source: str

    page_number: int

    chunk_index: int

    content: str

    score: float

    strategy: str