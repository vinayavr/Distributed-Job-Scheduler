from __future__ import annotations

from typing import TYPE_CHECKING
from datetime import datetime
import uuid

from sqlalchemy import Boolean, DateTime, Enum, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.utils.enums import WorkerStatus

if TYPE_CHECKING:
    from app.models.job import Job
    from app.models.job_execution import JobExecution
    from app.models.worker_heartbeat import WorkerHeartbeat


class Worker(Base):
    __tablename__ = "workers"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
    )

    worker_name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        unique=True,
    )

    hostname: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    process_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    status: Mapped[WorkerStatus] = mapped_column(
        Enum(
            WorkerStatus,
            name="worker_status",
            create_type=False,
        ),
        nullable=False,
    )

    is_enabled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    last_heartbeat_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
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

    current_jobs: Mapped[list["Job"]] = relationship(
        "Job",
        back_populates="current_worker",
    )

    executions: Mapped[list["JobExecution"]] = relationship(
        "JobExecution",
        back_populates="worker",
    )

    heartbeats: Mapped[list["WorkerHeartbeat"]] = relationship(
        "WorkerHeartbeat",
        back_populates="worker",
    )