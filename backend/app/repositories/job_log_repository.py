from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.job_log import JobLog
from app.repositories.base_repository import BaseRepository


class JobLogRepository(BaseRepository[JobLog]):
    def __init__(self, db: Session):
        super().__init__(db)

    def create(
        self,
        log: JobLog,
    ) -> JobLog:
        return self.add(log)

    def list_by_execution(
        self,
        execution_id,
    ):
        stmt = (
            select(JobLog)
            .where(
                JobLog.execution_id == execution_id
            )
            .order_by(JobLog.logged_at)
        )
        return self.db.scalars(stmt).all()