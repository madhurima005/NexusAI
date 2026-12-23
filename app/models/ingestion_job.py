import uuid
import enum

from datetime import datetime

from sqlalchemy import (
    String,
    Text,
    Integer,
    DateTime,
    ForeignKey,
    Enum,
    Index,
    UniqueConstraint,
    CheckConstraint,
    func,
    text
)

from sqlalchemy.dialects.postgresql import UUID

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from app.db.base import Base


class IngestionJobStatus(str, enum.Enum):

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class IngestionJob(Base):

    __tablename__ = "ingestion_jobs"

    __table_args__ = (

        UniqueConstraint(
            "document_id",
            "attempt_number",
            name="uq_document_ingestion_attempt"
        ),

        CheckConstraint(
            "attempt_number >= 1",
            name="ck_ingestion_attempt_number"
        ),

        Index(
            "ix_ingestion_jobs_status_created",
            "status",
            "created_at"
        ),

        Index(
            "uq_active_document_ingestion",
            "document_id",
            unique=True,
            postgresql_where=text(
                "status IN ('pending', 'running')"
            )
        )
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    document_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(
            "documents.id",
            ondelete="CASCADE"
        ),
        nullable=False
    )

    status: Mapped[IngestionJobStatus] = mapped_column(
        Enum(
            IngestionJobStatus,
            name="ingestion_job_status",
            values_callable=lambda enum_cls: [
                item.value for item in enum_cls
            ]
        ),
        default=IngestionJobStatus.PENDING,
        server_default="pending",
        nullable=False
    )

    attempt_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    current_stage: Mapped[str] = mapped_column(
        String(50),
        default="queued",
        server_default="queued",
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

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    document: Mapped["Document"] = relationship(
        back_populates="ingestion_jobs"
    )
    