import uuid
from app.models import DocumentChunk

from app.repositories.chunk_repository import (
    ChunkRepository
)

from app.rag.types import ProcessedDocument
from datetime import datetime, timezone

from app.db.session import SessionLocal

from app.models import (
    IngestionJob,
    IngestionJobStatus,
    DocumentStatus
)

from app.repositories.document_repository import (
    DocumentRepository
)

from app.repositories.ingestion_job_repository import (
    IngestionJobRepository
)

from app.core.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError
)

class IngestionJobService:

    def create_job(
        self,
        workspace_id: uuid.UUID,
        document_id: uuid.UUID
    ) -> tuple[IngestionJob, bool]:

        with SessionLocal.begin() as session:

            document_repo = DocumentRepository(session)

            job_repo = IngestionJobRepository(session)

            document = document_repo.get_for_update(
                workspace_id,
                document_id
            )

            if document is None:

                raise NotFoundError(
                    "Document not found."
                )

            active_job = job_repo.get_active_job(
                document_id
            )

            if active_job is not None:

                return active_job, False

            if document.status not in (
                DocumentStatus.PENDING,
                DocumentStatus.FAILED
            ):

                raise ConflictError(
                    "Document cannot be queued "
                    "in its current state."
                )
            if document.status == DocumentStatus.DELETING:
                raise ConflictError(
                    "Document is currently being deleted."
                )
            attempt_number = (
                job_repo.get_next_attempt_number(
                    document_id
                )
            )

            job = job_repo.create(
                document_id=document_id,
                attempt_number=attempt_number
            )

            document_repo.update_status(
                document,
                DocumentStatus.PENDING
            )

            return job, True

    def _get_locked_resources(
        self,
        session,
        workspace_id: uuid.UUID,
        document_id: uuid.UUID,
        job_id: uuid.UUID
    ):

        document_repo = DocumentRepository(session)

        job_repo = IngestionJobRepository(session)

        document = document_repo.get_for_update(
            workspace_id,
            document_id
        )

        if document is None:

            raise NotFoundError(
                "Document not found."
            )

        job = job_repo.get_by_id(job_id)

        if job is None or job.document_id != document.id:

            raise NotFoundError(
                "Ingestion job not found."
            )

        return document, job

    def start_job(
        self,
        workspace_id: uuid.UUID,
        document_id: uuid.UUID,
        job_id: uuid.UUID
    ) -> IngestionJob:

        with SessionLocal.begin() as session:

            document, job = self._get_locked_resources(
                session,
                workspace_id,
                document_id,
                job_id
            )

            if job.status != IngestionJobStatus.PENDING:

                raise ConflictError(
                    "Only pending jobs can be started."
                )

            if document.status != DocumentStatus.PENDING:

                raise ConflictError(
                    "Document is not pending."
                )
            if document.status == DocumentStatus.DELETING:
            
                raise ConflictError(
                    "Document is currently being deleted."
                )
            job.status = IngestionJobStatus.RUNNING

            job.current_stage = "parsing"

            job.started_at = datetime.now(timezone.utc)

            document.status = DocumentStatus.PROCESSING

            document.error_message = None

            session.flush()

            return job

    def update_stage(
        self,
        workspace_id: uuid.UUID,
        document_id: uuid.UUID,
        job_id: uuid.UUID,
        stage: str
    ) -> IngestionJob:

        stages = [
            "parsing",
            "chunking",
            "embedding",
            "indexing"
        ]

        if stage not in stages:

            raise ValidationError(
                "Invalid ingestion stage."
            )

        with SessionLocal.begin() as session:

            document, job = self._get_locked_resources(
                session,
                workspace_id,
                document_id,
                job_id
            )

            if job.status != IngestionJobStatus.RUNNING:

                raise ConflictError(
                    "Job is not running."
                )

            current_index = stages.index(
                job.current_stage
            )

            next_index = stages.index(stage)

            if next_index not in (
                current_index,
                current_index + 1
            ):

                raise ConflictError(
                    "Invalid stage transition."
                )

            job.current_stage = stage

            session.flush()

            return job

    def fail_job(
        self,
        workspace_id: uuid.UUID,
        document_id: uuid.UUID,
        job_id: uuid.UUID,
        error_message: str
    ) -> IngestionJob:

        with SessionLocal.begin() as session:

            document, job = self._get_locked_resources(
                session,
                workspace_id,
                document_id,
                job_id
            )

            if job.status != IngestionJobStatus.RUNNING:

                raise ConflictError(
                    "Only running jobs can fail."
                )

            job.status = IngestionJobStatus.FAILED

            job.error_message = error_message[:2000]

            job.completed_at = datetime.now(
                timezone.utc
            )

            document.status = DocumentStatus.FAILED

            document.error_message = job.error_message

            session.flush()

            return job

    def complete_job(
        self,
        workspace_id: uuid.UUID,
        document_id: uuid.UUID,
        job_id: uuid.UUID,
        processed_document: ProcessedDocument
    ) -> IngestionJob:
    
           
        if (
            processed_document.workspace_id != workspace_id
            or processed_document.document_id != document_id
        ):
            raise ValidationError(
                "Processed document ownership mismatch."
            )
            
        if processed_document.chunk_count == 0:
            raise ValidationError(
                "Cannot finalize an empty document."
            )
            
        with SessionLocal.begin() as session:
            
            document, job = self._get_locked_resources(
                session,
                workspace_id,
                document_id,
                job_id
            )
            
            if job.status != IngestionJobStatus.RUNNING:
                raise ConflictError(
                    "Job is not running."
                )
            
            if document.status != DocumentStatus.PROCESSING:
                raise ConflictError(
                    "Document is not processing."
                )
            
            if job.current_stage != "indexing":
                raise ConflictError(
                    "Job has not reached indexing stage."
                )
            
            chunk_repo = ChunkRepository(session)
            
            chunk_repo.delete_by_document(
                document_id
            )
            
            chunks = [
            
                DocumentChunk(
                    id=chunk.id,
                    document_id=chunk.document_id,
                    chunk_index=chunk.chunk_index,
                    page_number=chunk.page_number,
                    content=chunk.content,
                    vector_id=chunk.vector_id
                )
            
                for chunk in processed_document.chunks
            ]
            
            chunk_repo.create_many(chunks)
            
            document.page_count = (
                processed_document.page_count
            )
            
            document.chunk_count = (
                processed_document.chunk_count
            )
            
            document.status = DocumentStatus.INDEXED
            
            document.error_message = None
            
            job.status = IngestionJobStatus.COMPLETED
            
            job.current_stage = "completed"
            
            job.completed_at = datetime.now(
                timezone.utc
            )
            
            job.error_message = None
            
            session.flush()
            
            return job