import uuid

from dataclasses import dataclass


@dataclass(frozen=True)
class ProcessedChunk:

    id: uuid.UUID

    workspace_id: uuid.UUID

    document_id: uuid.UUID

    vector_id: str

    chunk_index: int

    page_number: int

    source: str

    content: str

    start_index: int | None = None


@dataclass(frozen=True)
class ProcessedDocument:

    workspace_id: uuid.UUID

    document_id: uuid.UUID

    filename: str

    page_count: int

    chunks: tuple[ProcessedChunk, ...]

    @property
    def chunk_count(self) -> int:

        return len(self.chunks)