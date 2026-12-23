import uuid
import logging

from app.db.session import SessionLocal

from app.models import DocumentStatus

from app.core.exceptions import (
    ConflictError,
    NotFoundError
)

from app.repositories.document_repository import (
    DocumentRepository
)

from app.repositories.ingestion_job_repository import (
    IngestionJobRepository
)

from app.rag.vector_store import WorkspaceVectorStore

from app.storage.factory import get_document_storage

logger = logging.getLogger(__name__)

class DocumentDeletionService:

   def __init__(
        self,
        vector_store=None,
        storage=None
    ):

    self.vector_store = (
        vector_store
        if vector_store is not None
        else WorkspaceVectorStore()
    )

    self.storage = (
        storage
        if storage is not None
        else get_document_storage()
    )

    def _prepare_deletion(
        self,
        workspace_id: uuid.UUID,
        document_id: uuid.UUID
    ) -> str | None:

        with SessionLocal.begin() as session:

            document_repo = DocumentRepository(
                session
            )

            job_repo = IngestionJobRepository(
                session
            )

            document = document_repo.get_for_update(
                workspace_id,
                document_id
            )

            if document is None:

                return None

            if document.status == DocumentStatus.PROCESSING:

                raise ConflictError(
                    "Cannot delete a processing document."
                )

            active_job = job_repo.get_active_job(
                document_id
            )

            if active_job is not None:

                raise ConflictError(
                    "Document has an active ingestion job."
                )

            document.status = DocumentStatus.DELETING

            document.error_message = None

            session.flush()

            return document.storage_path

    def _finalize_deletion(
        self,
        workspace_id: uuid.UUID,
        document_id: uuid.UUID
    ) -> None:

        with SessionLocal.begin() as session:

            repository = DocumentRepository(
                session
            )

            document = repository.get_for_update(
                workspace_id,
                document_id
            )

            if document is None:

                return

            if document.status != DocumentStatus.DELETING:

                raise ConflictError(
                    "Document is not in deleting state."
                )

            repository.delete(document)
    def delete_document(
        self,
        workspace_id: uuid.UUID,
        document_id: uuid.UUID
    ) -> bool:

        storage_path = self._prepare_deletion(
            workspace_id,
            document_id
        )

        if storage_path is None:

            return False

        try:

            deleted_vectors = (
                self.vector_store.delete_document_vectors(
                    workspace_id=workspace_id,
                    document_id=document_id
                )
            )

            logger.info(
                "Removed %s vectors for document %s",
                deleted_vectors,
                document_id
            )

            self.storage.delete_document(
                storage_path
            )

            self._finalize_deletion(
                workspace_id,
                document_id
            )

            return True

        except Exception:

            logger.exception(
                "Document deletion failed for %s",
                document_id
            )

            # Preserve the DELETING state.
            # A subsequent request can retry cleanup.

            raise