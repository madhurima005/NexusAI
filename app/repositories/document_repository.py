import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Document, DocumentStatus

class DocumentRepository:

    def __init__(self, session: Session):

        self.session = session

    def create(
    self,
    workspace_id: uuid.UUID,
    filename: str,
    content_hash: str,
    storage_path: str,
    document_id: uuid.UUID | None = None
    ) -> Document:

        document = Document(
            id=document_id or uuid.uuid4(),
            workspace_id=workspace_id,
            filename=filename,
            content_hash=content_hash,
            storage_path=storage_path,
            status=DocumentStatus.PENDING
        )

        self.session.add(document)

        self.session.flush()

        return document

    def get_by_id(
        self,
        workspace_id: uuid.UUID,
        document_id: uuid.UUID
    ) -> Document | None:

        statement = select(Document).where(
            Document.id == document_id,
            Document.workspace_id == workspace_id
        )

        return self.session.scalars(
            statement
        ).one_or_none()

    def get_by_hash(
        self,
        workspace_id: uuid.UUID,
        content_hash: str
    ) -> Document | None:

        statement = select(Document).where(
            Document.workspace_id == workspace_id,
            Document.content_hash == content_hash
        )

        return self.session.scalars(
            statement
        ).one_or_none()

    def list_by_workspace(
        self,
        workspace_id: uuid.UUID,
        offset: int = 0,
        limit: int = 20
    ) -> list[Document]:

        statement = (
            select(Document)
            .where(
                Document.workspace_id == workspace_id
            )
            .order_by(
                Document.created_at.desc(),
                Document.id
            )
            .offset(offset)
            .limit(limit)
        )

        return list(
            self.session.scalars(statement).all()
        )

    def update_status(
        self,
        document: Document,
        status: DocumentStatus,
        error_message: str | None = None
    ) -> Document:

        document.status = status

        document.error_message = error_message

        self.session.flush()

        return document

    def update_counts(
        self,
        document: Document,
        page_count: int,
        chunk_count: int
    ) -> Document:

        document.page_count = page_count

        document.chunk_count = chunk_count

        self.session.flush()

        return document

    def delete(
        self,
        document: Document
    ) -> None:

        self.session.delete(document)

        self.session.flush()

    def get_for_update(
        self,
        workspace_id: uuid.UUID,
        document_id: uuid.UUID
    ):

        statement = (
            select(Document)
            .where(
                Document.id == document_id,

                Document.workspace_id == workspace_id
            )
            .with_for_update()
        )

        return self.session.scalars(
            statement
        ).one_or_none()