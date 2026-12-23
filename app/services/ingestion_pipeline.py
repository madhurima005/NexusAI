import uuid
import logging

from app.models import (
    DocumentStatus,
    IngestionJobStatus
)

from app.services.document_service import (
    DocumentService
)

from app.services.ingestion_job_service import (
    IngestionJobService
)

from app.services.document_processing_service import (
    DocumentProcessingService
)

from app.rag.vector_store import WorkspaceVectorStore

from app.core.exceptions import ConflictError


logger = logging.getLogger(__name__)


class IngestionPipeline:

    def __init__(self, vector_store=None):

        self.document_service = DocumentService()

        self.job_service = IngestionJobService()

        self.processing_service = (
            DocumentProcessingService()
        )

        self.vector_store = (
            vector_store
            if vector_store is not None
            else WorkspaceVectorStore()
        )

    def ingest_document(
        self,
        workspace_id: uuid.UUID,
        document_id: uuid.UUID
    ):

        document = self.document_service.get_document(
            workspace_id,
            document_id
        )

        if document.status == DocumentStatus.INDEXED:
            return document

        job, _ = self.job_service.create_job(
            workspace_id,
            document_id
        )

        if job.status != IngestionJobStatus.PENDING:
            raise ConflictError(
                "Document ingestion is already running."
            )

        # Claim the job before entering failure handling.
        self.job_service.start_job(
            workspace_id,
            document_id,
            job.id
        )

        processed_document = None

        finalizing = False

        try:

            def update_stage(stage: str):

                self.job_service.update_stage(
                    workspace_id,
                    document_id,
                    job.id,
                    stage
                )

            processed_document = (
                self.processing_service.process_document(
                    workspace_id=workspace_id,
                    document_id=document_id,
                    on_stage=update_stage
                )
            )

            update_stage("embedding")

            self.vector_store.add_document(
                processed_document
            )

            update_stage("indexing")

            finalizing = True

            self.job_service.complete_job(
                workspace_id=workspace_id,
                document_id=document_id,
                job_id=job.id,
                processed_document=processed_document
            )

        except Exception:

            logger.exception(
                "Ingestion failed for document %s",
                document_id
            )

            # A commit failure can have an uncertain outcome.
            # Do not blindly delete potentially committed vectors.
            if finalizing:

                try:
                    current_document = (
                        self.document_service.get_document(
                            workspace_id,
                            document_id
                        )
                    )
                except Exception:
                    logger.exception(
                        "Unable to verify finalization outcome."
                    )
                    raise

                if current_document.status == DocumentStatus.INDEXED:
                    return current_document

            if processed_document is not None:

                try:

                    self.vector_store.delete_vectors(
                        workspace_id=workspace_id,
                        vector_ids=[
                            chunk.vector_id
                            for chunk in processed_document.chunks
                        ]
                    )

                except Exception:

                    logger.exception(
                        "Vector cleanup failed."
                    )

            try:

                self.job_service.fail_job(
                    workspace_id,
                    document_id,
                    job.id,
                    "Document ingestion failed. Check server logs."
                )

            except Exception:

                logger.exception(
                    "Failed to update ingestion job status."
                )

            raise

        return self.document_service.get_document(
            workspace_id,
            document_id
        )

    def upload_and_ingest(
        self,
        workspace_id: uuid.UUID,
        filename: str,
        file_bytes: bytes
    ):

        document, created = (
            self.document_service.register_document(
                workspace_id=workspace_id,
                filename=filename,
                file_bytes=file_bytes
            )
        )

        indexed_document = self.ingest_document(
            workspace_id=workspace_id,
            document_id=document.id
        )

        return indexed_document, created