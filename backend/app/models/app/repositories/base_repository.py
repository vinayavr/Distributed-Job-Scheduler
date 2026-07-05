from __future__ import annotations

from typing import Generic, TypeVar

from sqlalchemy.orm import Session

T = TypeVar("T")


class BaseRepository(Generic[T]):
    def __init__(self, db: Session):
        self.db = db

    def add(self, entity: T) -> T:
        self.db.add(entity)
        self.db.flush()
        self.db.refresh(entity)
        return entity

    def get(self, model: type[T], entity_id):
        return self.db.get(model, entity_id)

    def delete(self, entity: T):
        self.db.delete(entity)

    def commit(self):
        self.db.commit()

    def rollback(self):
        self.db.rollback()