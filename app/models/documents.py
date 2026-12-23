import uuid
import enum
import hashlib
from datetime import datetime

from sqlalchemy import (
    String,
    Text,
    Integer,
    ForeignKey,
    DateTime,
    Enum,
    UniqueConstraint,
    CheckConstraint,
    Index,
    func
)

from sqlalchemy.dialects.postgresql import UUID

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from app.db.base import Base

content_hash: Mapped[str] = mapped_column(
    String(64),
    nullable=False
)

class DocumentStatus(str, enum.Enum):

    PENDING = "pending"

    PROCESSING = "processing"

    INDEXED = "indexed"

    FAILED = "failed"

    DELETING = "deleting"

class Document(Base):

    __tablename__ = "documents"

    __table_args__ = (

        UniqueConstraint(
            "workspace_id",
            "content_hash",
            name="uq_workspace_content_hash"
        ),

        Index(
            "ix_documents_workspace_status",
            "workspace_id",
            "status"
        ),

        CheckConstraint(
            "page_count >= 0",
            name="ck_document_page_count"
        ),

        CheckConstraint(
            "chunk_count >= 0",
            name="ck_document_chunk_count"
        )
        
    )
    ingestion_jobs: Mapped[list["IngestionJob"]] = relationship(
        back_populates="document",
        cascade="all, delete-orphan",
        passive_deletes=True
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    workspace_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(
            "workspaces.id",
            ondelete="CASCADE"
        ),
        nullable=False
    )

    filename: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    content_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False
    )

    storage_path: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    status: Mapped[DocumentStatus] = mapped_column(
        Enum(
            DocumentStatus,
            name="document_status",
            values_callable=lambda enum_cls: [
                item.value for item in enum_cls
            ]
        ),
        default=DocumentStatus.PENDING,
        server_default="pending",
        nullable=False
    )

    page_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        server_default="0",
        nullable=False
    )

    chunk_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        server_default="0",
        nullable=False
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    workspace: Mapped["Workspace"] = relationship(
        back_populates="documents"
    )

    chunks: Mapped[list["DocumentChunk"]] = relationship(
        back_populates="document",
        cascade="all, delete-orphan",
        passive_deletes=True
    )