from __future__ import annotations

from typing import TYPE_CHECKING
from datetime import datetime
import uuid

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.project import Project
    from app.models.retry_policy import RetryPolicy
    from app.models.job_batch import JobBatch
    from app.models.scheduled_job import ScheduledJob
    from app.models.job import Job


class Queue(Base):
    __tablename__ = "queues"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
    )

    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(
            "projects.id",
            ondelete="CASCADE",
        ),
        nullable=False,
    )

    retry_policy_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(
            "retry_policies.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    priority: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    max_concurrency: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    is_paused: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    project: Mapped["Project"] = relationship(
        "Project",
        back_populates="queues",
    )

    retry_policy: Mapped["RetryPolicy"] = relationship(
        "RetryPolicy",
        back_populates="queues",
    )

    job_batches: Mapped[list["JobBatch"]] = relationship(
        "JobBatch",
        back_populates="queue",
    )

    scheduled_jobs: Mapped[list["ScheduledJob"]] = relationship(
        "ScheduledJob",
        back_populates="queue",
    )

    jobs: Mapped[list["Job"]] = relationship(
        "Job",
        back_populates="queue",
    )