from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.dead_letter_job import DeadLetterJob
from app.repositories.base_repository import BaseRepository


class DeadLetterRepository(
    BaseRepository[DeadLetterJob]
):
    def __init__(self, db: Session):
        super().__init__(db)

    def create(
        self,
        dead_letter: DeadLetterJob,
    ) -> DeadLetterJob:
        return self.add(dead_letter)

    def get_by_job(
        self,
        job_id,
    ):
        stmt = (
            select(DeadLetterJob)
            .where(
                DeadLetterJob.job_id == job_id
            )
        )
        return self.db.scalar(stmt)

    def list_all(self):
        stmt = (
            select(DeadLetterJob)
            .order_by(
                DeadLetterJob.moved_at.desc()
            )
        )
        return self.db.scalars(stmt).all()