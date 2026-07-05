from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.worker import Worker
from app.utils.enums import WorkerStatus
from app.repositories.base_repository import BaseRepository


class WorkerRepository(BaseRepository[Worker]):
    def __init__(self, db: Session):
        super().__init__(db)

    def create(self, worker: Worker) -> Worker:
        return self.add(worker)

    def get_by_id(self, worker_id):
        return self.db.get(Worker, worker_id)

    def get_by_name(self, worker_name: str):
        stmt = (
            select(Worker)
            .where(Worker.worker_name == worker_name)
        )
        return self.db.scalar(stmt)

    def list_active(self):
        stmt = (
            select(Worker)
            .where(Worker.status == WorkerStatus.ACTIVE)
            .order_by(Worker.started_at)
        )
        return self.db.scalars(stmt).all()

    def update(self):
        self.db.flush()

    def delete_worker(self, worker: Worker):
        self.delete(worker)