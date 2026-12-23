import logging
import uuid

from app.services.ingestion_pipeline import IngestionPipeline

logger = logging.getLogger(__name__)


def process_document_task(
    workspace_id: uuid.UUID,
    document_id: uuid.UUID
):
    try:
        pipeline = IngestionPipeline()

        pipeline.ingest_document(
            workspace_id=workspace_id,
            document_id=document_id
        )

        logger.info(
            "Document ingestion completed: %s",
            document_id
        )

    except Exception:
        logger.exception(
            "Document ingestion failed: %s",
            document_id
        )