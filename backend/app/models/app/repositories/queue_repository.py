from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.queue import Queue
from app.repositories.base_repository import BaseRepository


class QueueRepository(BaseRepository[Queue]):
    def __init__(self, db: Session):
        super().__init__(db)

    def create(self, queue: Queue) -> Queue:
        return self.add(queue)

    def get_by_id(self, queue_id):
        return self.db.get(Queue, queue_id)

    def get_by_name(self, project_id, name: str):
        stmt = (
            select(Queue)
            .where(
                Queue.project_id == project_id,
                Queue.name == name,
            )
        )
        return self.db.scalar(stmt)

    def list_by_project(self, project_id):
        stmt = (
            select(Queue)
            .where(Queue.project_id == project_id)
            .order_by(Queue.priority.desc(), Queue.name)
        )
        return self.db.scalars(stmt).all()

    def list_active(self):
        stmt = (
            select(Queue)
            .where(Queue.is_paused.is_(False))
            .order_by(Queue.priority.desc())
        )
        return self.db.scalars(stmt).all()

    def pause(self, queue: Queue):
        queue.is_paused = True
        self.db.flush()

    def resume(self, queue: Queue):
        queue.is_paused = False
        self.db.flush()

    def update(self):
        self.db.flush()

    def delete_queue(self, queue: Queue):
        self.delete(queue)