from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.job_execution import JobExecution
from app.repositories.base_repository import BaseRepository


class JobExecutionRepository(BaseRepository[JobExecution]):
    def __init__(self, db: Session):
        super().__init__(db)

    def create(
        self,
        execution: JobExecution,
    ) -> JobExecution:
        return self.add(execution)

    def get_by_id(self, execution_id):
        return self.db.get(
            JobExecution,
            execution_id,
        )

    def list_by_job(
        self,
        job_id,
    ):
        stmt = (
            select(JobExecution)
            .where(JobExecution.job_id == job_id)
            .order_by(
                JobExecution.started_at.desc()
            )
        )
        return self.db.scalars(stmt).all()

    def list_by_worker(
        self,
        worker_id,
    ):
        stmt = (
            select(JobExecution)
            .where(
                JobExecution.worker_id == worker_id
            )
            .order_by(
                JobExecution.started_at.desc()
            )
        )
        return self.db.scalars(stmt).all()

    def update(self):
        self.db.flush()