import uuid

from sqlalchemy import select, func

from sqlalchemy.orm import Session

from app.models import (
    IngestionJob,
    IngestionJobStatus
)


class IngestionJobRepository:

    def __init__(self, session: Session):

        self.session = session

    def create(
        self,
        document_id: uuid.UUID,
        attempt_number: int
    ) -> IngestionJob:

        job = IngestionJob(
            document_id=document_id,
            attempt_number=attempt_number,
            status=IngestionJobStatus.PENDING,
            current_stage="queued"
        )

        self.session.add(job)

        self.session.flush()

        return job

    def get_by_id(
        self,
        job_id: uuid.UUID
    ) -> IngestionJob | None:

        return self.session.get(
            IngestionJob,
            job_id
        )

    def get_active_job(
        self,
        document_id: uuid.UUID
    ) -> IngestionJob | None:

        statement = select(IngestionJob).where(

            IngestionJob.document_id == document_id,

            IngestionJob.status.in_([
                IngestionJobStatus.PENDING,
                IngestionJobStatus.RUNNING
            ])
        )

        return self.session.scalars(
            statement
        ).one_or_none()

    def get_next_attempt_number(
        self,
        document_id: uuid.UUID
    ) -> int:

        statement = select(
            func.max(IngestionJob.attempt_number)
        ).where(
            IngestionJob.document_id == document_id
        )

        latest_attempt = self.session.scalar(
            statement
        )

        return (latest_attempt or 0) + 1

    def list_by_document(
        self,
        document_id: uuid.UUID
    ) -> list[IngestionJob]:

        statement = (
            select(IngestionJob)
            .where(
                IngestionJob.document_id == document_id
            )
            .order_by(
                IngestionJob.attempt_number.desc()
            )
        )

        return list(
            self.session.scalars(statement).all()
        )