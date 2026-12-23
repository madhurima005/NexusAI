import uuid

from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from app.models import DocumentChunk
import uuid

from sqlalchemy import select

from app.models import (
    Document,
    DocumentChunk,
    DocumentStatus
)

class ChunkRepository:

    def __init__(self, session: Session):

        self.session = session

    def create_many(
        self,
        chunks: list[DocumentChunk]
    ) -> list[DocumentChunk]:

        self.session.add_all(chunks)

        self.session.flush()

        return chunks

    def list_by_document(
        self,
        document_id: uuid.UUID
    ) -> list[DocumentChunk]:

        statement = (
            select(DocumentChunk)
            .where(
                DocumentChunk.document_id == document_id
            )
            .order_by(
                DocumentChunk.chunk_index
            )
        )

        return list(
            self.session.scalars(statement).all()
        )

    def get_vector_ids(
        self,
        document_id: uuid.UUID
    ) -> list[str]:

        statement = select(
            DocumentChunk.vector_id
        ).where(
            DocumentChunk.document_id == document_id
        )

        return list(
            self.session.scalars(statement).all()
        )

    def delete_by_document(
        self,
        document_id: uuid.UUID
    ) -> None:

        statement = delete(DocumentChunk).where(
            DocumentChunk.document_id == document_id
        )

        self.session.execute(statement)

    def get_indexed_chunks_by_vector_ids(
        self,
        workspace_id: uuid.UUID,
        vector_ids: list[str]
    ):

        if not vector_ids:
            return {}

        statement = (
            select(
                DocumentChunk,
                Document.filename
            )
            .join(
                Document,
                Document.id == DocumentChunk.document_id
            )
            .where(
                Document.workspace_id == workspace_id,

                Document.status == DocumentStatus.INDEXED,

                DocumentChunk.vector_id.in_(vector_ids)
            )
        )

        rows = self.session.execute(
            statement
        ).all()

        return {
            chunk.vector_id: (chunk, filename)
            for chunk, filename in rows
        }