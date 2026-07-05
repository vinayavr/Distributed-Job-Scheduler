from __future__ import annotations

from typing import TYPE_CHECKING
from datetime import datetime
import uuid

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.queue import Queue
    from app.models.job import Job


class JobBatch(Base):
    __tablename__ = "job_batches"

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

    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    total_jobs: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    completed_jobs: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    failed_jobs: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    cancelled_jobs: Mapped[int] = mapped_column(
        Integer,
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

    queue: Mapped["Queue"] = relationship(
        "Queue",
        back_populates="job_batches",
    )

    jobs: Mapped[list["Job"]] = relationship(
        "Job",
        back_populates="batch",
    )