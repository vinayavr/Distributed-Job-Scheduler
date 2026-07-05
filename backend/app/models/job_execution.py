from __future__ import annotations

from typing import TYPE_CHECKING
from datetime import datetime
import uuid

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.utils.enums import ExecutionStatus

if TYPE_CHECKING:
    from app.models.job import Job
    from app.models.worker import Worker
    from app.models.job_log import JobLog
    from app.models.dead_letter_job import DeadLetterJob


class JobExecution(Base):
    __tablename__ = "job_executions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
    )

    job_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(
            "jobs.id",
            ondelete="CASCADE",
        ),
        nullable=False,
    )

    worker_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(
            "workers.id",
            ondelete="SET NULL",
        ),
        nullable=True,
    )

    attempt_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    status: Mapped[ExecutionStatus] = mapped_column(
        Enum(
            ExecutionStatus,
            name="execution_status",
            create_type=False,
        ),
        nullable=False,
    )

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    finished_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    duration_ms: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    result: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    job: Mapped["Job"] = relationship(
        "Job",
        back_populates="executions",
    )

    worker: Mapped["Worker | None"] = relationship(
        "Worker",
        back_populates="executions",
    )

    logs: Mapped[list["JobLog"]] = relationship(
        "JobLog",
        back_populates="execution",
    )

    dead_letter_entry: Mapped["DeadLetterJob | None"] = relationship(
        "DeadLetterJob",
        back_populates="execution",
        uselist=False,
    )