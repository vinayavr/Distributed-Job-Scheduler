from __future__ import annotations

from typing import TYPE_CHECKING
from datetime import datetime
import uuid

from sqlalchemy import DateTime, Enum, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.utils.enums import RetryStrategy

if TYPE_CHECKING:
    from app.models.queue import Queue


class RetryPolicy(Base):
    __tablename__ = "retry_policies"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    strategy: Mapped[RetryStrategy] = mapped_column(
        Enum(
            RetryStrategy,
            name="retry_strategy",
            create_type=False,
        ),
        nullable=False,
    )

    max_attempts: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    initial_delay_seconds: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    backoff_multiplier: Mapped[float | None] = mapped_column(
        Numeric(5, 2),
        nullable=True,
    )

    max_delay_seconds: Mapped[int | None] = mapped_column(
        Integer,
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

    queues: Mapped[list["Queue"]] = relationship(
        "Queue",
        back_populates="retry_policy",
    )