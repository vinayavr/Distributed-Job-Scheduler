from __future__ import annotations

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.job import Job
from app.utils.enums import JobStatus
from app.repositories.base_repository import BaseRepository


class JobRepository(BaseRepository[Job]):
    def __init__(self, db: Session):
        super().__init__(db)

    def create(self, job: Job) -> Job:
        return self.add(job)

    def get_by_id(self, job_id):
        return self.db.get(Job, job_id)

    def list_by_queue(self, queue_id):
        stmt = (
            select(Job)
            .where(Job.queue_id == queue_id)
            .order_by(Job.created_at.desc())
        )
        return self.db.scalars(stmt).all()

    def list_by_status(self, status: JobStatus):
        stmt = (
            select(Job)
            .where(Job.status == status)
            .order_by(Job.created_at)
        )
        return self.db.scalars(stmt).all()

    def enqueue(self, job: Job):
        job.status = JobStatus.QUEUED
        return self.add(job)

    def mark_claimed(
        self,
        job: Job,
        worker_id,
    ):
        job.status = JobStatus.CLAIMED
        job.current_worker_id = worker_id
        job.claimed_at = datetime.utcnow()
        self.db.flush()

    def mark_running(self, job: Job):
        job.status = JobStatus.RUNNING
        job.started_at = datetime.utcnow()
        self.db.flush()

    def mark_completed(self, job: Job):
        job.status = JobStatus.COMPLETED
        job.completed_at = datetime.utcnow()
        self.db.flush()

    def mark_failed(self, job: Job):
        job.status = JobStatus.FAILED
        self.db.flush()

    def mark_cancelled(self, job: Job):
        job.status = JobStatus.CANCELLED
        self.db.flush()

    def update(self):
        self.db.flush()

    def delete_job(self, job: Job):
        self.delete(job)