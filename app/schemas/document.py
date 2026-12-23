import uuid

from datetime import datetime
from pydantic import BaseModel, ConfigDict

from app.models.documents import DocumentStatus


class DocumentResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    workspace_id: uuid.UUID
    filename: str
    status: DocumentStatus
    page_count: int
    chunk_count: int
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime


class DocumentUploadResponse(BaseModel):

    document: DocumentResponse
    created: bool