from __future__ import annotations

from typing import TYPE_CHECKING
from datetime import datetime
import uuid

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.utils.enums import JobStatus

if TYPE_CHECKING:
    from app.models.queue import Queue
    from app.models.job_batch import JobBatch
    from app.models.scheduled_job import ScheduledJob
    from app.models.worker import Worker
    from app.models.job_execution import JobExecution
    from app.models.dead_letter_job import DeadLetterJob


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
    )

    queue_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(
            "queues.id",
            ondelete="CASCADE",
        ),
        nullable=False,
    )

    batch_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(
            "job_batches.id",
            ondelete="SET NULL",
        ),
        nullable=True,
    )

    scheduled_job_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(
            "scheduled_jobs.id",
            ondelete="SET NULL",
        ),
        nullable=True,
    )

    current_worker_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(
            "workers.id",
            ondelete="SET NULL",
        ),
        nullable=True,
    )

    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    payload: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
    )

    idempotency_key: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    status: Mapped[JobStatus] = mapped_column(
        Enum(
            JobStatus,
            name="job_status",
            create_type=False,
        ),
        nullable=False,
    )

    priority: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    attempt_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    max_attempts: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    scheduled_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    claimed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    queue: Mapped["Queue"] = relationship(
        "Queue",
        back_populates="jobs",
    )

    batch: Mapped["JobBatch | None"] = relationship(
        "JobBatch",
        back_populates="jobs",
    )

    scheduled_job: Mapped["ScheduledJob | None"] = relationship(
        "ScheduledJob",
        back_populates="jobs",
    )

    current_worker: Mapped["Worker | None"] = relationship(
        "Worker",
        back_populates="current_jobs",
    )

    executions: Mapped[list["JobExecution"]] = relationship(
        "JobExecution",
        back_populates="job",
    )

    dead_letter_entry: Mapped["DeadLetterJob | None"] = relationship(
        "DeadLetterJob",
        back_populates="job",
        uselist=False,
    )