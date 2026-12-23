from langchain_core.documents import Document

from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)

from app.core.config import settings

from app.core.exceptions import ValidationError


def split_documents(
    documents: list[Document],
    chunk_size: int | None = None,
    chunk_overlap: int | None = None
) -> list[Document]:

    if chunk_size is None:

        chunk_size = settings.CHUNK_SIZE

    if chunk_overlap is None:

        chunk_overlap = settings.CHUNK_OVERLAP

    if chunk_size <= 0:

        raise ValidationError(
            "Chunk size must be positive."
        )

    if not 0 <= chunk_overlap < chunk_size:

        raise ValidationError(
            "Invalid chunk overlap."
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        add_start_index=True
    )

    chunks = [
        chunk
        for chunk in splitter.split_documents(
            documents
        )
        if chunk.page_content.strip()
    ]

    if not chunks:

        raise ValidationError(
            "No readable chunks were generated."
        )

    for index, chunk in enumerate(chunks):

        chunk.metadata["chunk_index"] = index

        chunk.metadata["chunk_size"] = len(
            chunk.page_content
        )

    return chunks