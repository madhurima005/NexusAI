import uuid

from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    HTTPException,
    Response
)

from app.core.config import settings
from app.core.exceptions import NotFoundError

from app.api.dependencies import get_authorized_workspace

from app.schemas.document import (
    DocumentResponse,
    DocumentUploadResponse
)

from app.services.document_service import DocumentService
from app.services.ingestion_pipeline import IngestionPipeline
from app.services.document_deletion_service import (
    DocumentDeletionService
)

from fastapi import BackgroundTasks

from app.models.documents import DocumentStatus
from app.tasks.ingestion import process_document_task


router = APIRouter(
    prefix="/workspaces/{workspace_id}/documents",
    tags=["Documents"]
)

document_service = DocumentService()

@router.post(
    "",
    response_model=DocumentUploadResponse,
    status_code=202
)
def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    workspace=Depends(get_authorized_workspace)
):
    filename = Path(file.filename or "").name

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=415,
            detail="Only PDF files are supported."
        )

    max_size = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    file_bytes = file.file.read(max_size + 1)

    if len(file_bytes) > max_size:
        raise HTTPException(
            status_code=413,
            detail="File exceeds maximum upload size."
        )

    if not file_bytes.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file."
        )

    document, created = document_service.register_document(
        workspace_id=workspace.id,
        filename=filename,
        file_bytes=file_bytes
    )

    if document.status in (
        DocumentStatus.PENDING,
        DocumentStatus.FAILED
    ):
        background_tasks.add_task(
            process_document_task,
            workspace.id,
            document.id
        )

    return {
        "document": document,
        "created": created
    }
@router.get(
    "",
    response_model=list[DocumentResponse]
)
def list_documents(
    workspace=Depends(get_authorized_workspace)
):
    return document_service.list_documents(
        workspace_id=workspace.id
    )

@router.get(
    "/{document_id}",
    response_model=DocumentResponse
)
def get_document(
    document_id: uuid.UUID,
    workspace=Depends(get_authorized_workspace)
):
    return document_service.get_document(
        workspace_id=workspace.id,
        document_id=document_id
    )
@router.delete(
    "/{document_id}",
    status_code=204
)
def delete_document(
    document_id: uuid.UUID,
    workspace=Depends(get_authorized_workspace)
):
    deletion_service = DocumentDeletionService()

    deleted = deletion_service.delete_document(
        workspace_id=workspace.id,
        document_id=document_id
    )

    if not deleted:
        raise NotFoundError("Document not found.")

    return Response(status_code=204)