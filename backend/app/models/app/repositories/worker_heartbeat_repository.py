from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.worker_heartbeat import WorkerHeartbeat
from app.repositories.base_repository import BaseRepository


class WorkerHeartbeatRepository(BaseRepository[WorkerHeartbeat]):
    def __init__(self, db: Session):
        super().__init__(db)

    def create(
        self,
        heartbeat: WorkerHeartbeat,
    ) -> WorkerHeartbeat:
        return self.add(heartbeat)

    def list_by_worker(
        self,
        worker_id,
    ):
        stmt = (
            select(WorkerHeartbeat)
            .where(
                WorkerHeartbeat.worker_id == worker_id
            )
            .order_by(
                WorkerHeartbeat.heartbeat_at.desc()
            )
        )
        return self.db.scalars(stmt).all()

    def latest(
        self,
        worker_id,
    ):
        stmt = (
            select(WorkerHeartbeat)
            .where(
                WorkerHeartbeat.worker_id == worker_id
            )
            .order_by(
                WorkerHeartbeat.heartbeat_at.desc()
            )
            .limit(1)
        )
        return self.db.scalar(stmt)