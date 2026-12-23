import uuid
import logging

from sqlalchemy.exc import IntegrityError

from app.db.session import SessionLocal
from app.models import Document

from app.repositories.workspace_repository import (
    WorkspaceRepository
)

from app.repositories.document_repository import (
    DocumentRepository
)

from app.storage.factory import get_document_storage

from app.utils.hashing import calculate_content_hash
from app.utils.file_validation import validate_pdf

from app.core.exceptions import (
    NotFoundError,
    ValidationError
)


logger = logging.getLogger(__name__)


class DocumentService:

    def __init__(self, storage=None):

        self.storage = (
            storage if storage is not None
            else get_document_storage()
        )

    def register_document(
        self,
        workspace_id: uuid.UUID,
        filename: str,
        file_bytes: bytes
    ) -> tuple[Document, bool]:

        filename = validate_pdf(
            filename,
            file_bytes
        )

        content_hash = calculate_content_hash(
            file_bytes
        )

        document_id = uuid.uuid4()

        storage_path = None

        try:

            with SessionLocal.begin() as session:

                workspace_repo = WorkspaceRepository(
                    session
                )

                document_repo = DocumentRepository(
                    session
                )

                workspace = workspace_repo.get_by_id(
                    workspace_id
                )

                if workspace is None:

                    raise NotFoundError(
                        "Workspace not found."
                    )

                existing_document = (
                    document_repo.get_by_hash(
                        workspace_id=workspace_id,
                        content_hash=content_hash
                    )
                )

                if existing_document is not None:

                    return existing_document, False

                storage_path = (
                    self.storage.save_document(
                        workspace_id=workspace_id,
                        document_id=document_id,
                        file_bytes=file_bytes
                    )
                )

                document = document_repo.create(
                    document_id=document_id,
                    workspace_id=workspace_id,
                    filename=filename,
                    content_hash=content_hash,
                    storage_path=storage_path
                )

            return document, True

        except IntegrityError as error:

            self._cleanup_file(storage_path)

            constraint_name = getattr(
                getattr(error.orig, "diag", None),
                "constraint_name",
                None
            )

            if constraint_name != (
                "uq_workspace_content_hash"
            ):

                raise

            with SessionLocal() as session:

                document_repo = DocumentRepository(
                    session
                )

                existing_document = (
                    document_repo.get_by_hash(
                        workspace_id=workspace_id,
                        content_hash=content_hash
                    )
                )

                if existing_document is not None:

                    return existing_document, False

            raise

        except Exception:

            self._cleanup_file(storage_path)

            raise

    def _cleanup_file(
        self,
        storage_path: str | None
    ) -> None:

        if storage_path is None:

            return

        try:

            self.storage.delete_document(
                storage_path
            )

        except Exception:

            logger.exception(
                "Failed to clean up document file: %s",
                storage_path
            )

    def get_document(
        self,
        workspace_id: uuid.UUID,
        document_id: uuid.UUID
    ) -> Document:

        with SessionLocal() as session:

            repository = DocumentRepository(
                session
            )

            document = repository.get_by_id(
                workspace_id=workspace_id,
                document_id=document_id
            )

            if document is None:

                raise NotFoundError(
                    "Document not found."
                )

            return document

    def list_documents(
        self,
        workspace_id: uuid.UUID,
        offset: int = 0,
        limit: int = 20
    ) -> list[Document]:

        if offset < 0:

            raise ValidationError(
                "Offset cannot be negative."
            )

        if not 1 <= limit <= 100:

            raise ValidationError(
                "Limit must be between 1 and 100."
            )

        with SessionLocal() as session:

            workspace_repo = WorkspaceRepository(
                session
            )

            if workspace_repo.get_by_id(
                workspace_id
            ) is None:

                raise NotFoundError(
                    "Workspace not found."
                )

            document_repo = DocumentRepository(
                session
            )

            return document_repo.list_by_workspace(
                workspace_id=workspace_id,
                offset=offset,
                limit=limit
            )