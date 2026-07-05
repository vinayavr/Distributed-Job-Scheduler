from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.job import Job
from app.models.job_execution import JobExecution
from app.utils.enums import JobStatus, ExecutionStatus
from backend.app.models import job


class QueueEngine:

    def __init__(self, db: Session):
        self.db = db

    def enqueue_job(self, job: Job) -> Job:
        try:
            job.status = JobStatus.QUEUED

            self.db.add(job)
            self.db.commit()
            self.db.refresh(job)

            return job

        except Exception:
            self.db.rollback()
            raise

    def claim_next_job(
    self,
    queue_id,
    worker_id,
) -> Job | None:

        try:

            stmt = (
                select(Job)
                .where(
                    Job.queue_id == queue_id,
                    Job.status == JobStatus.QUEUED,
                )
                .order_by(
                    Job.priority.desc(),
                    Job.created_at,
                )
                .with_for_update(skip_locked=True)
                .limit(1)
            )

            job = self.db.scalar(stmt)

            if job is None:
                return None

            now = datetime.now(timezone.utc)

            job.status = JobStatus.CLAIMED
            job.current_worker_id = worker_id
            job.claimed_at = now
            job.updated_at = now
            job.attempt_count += 1

            execution = JobExecution(
                job_id=job.id,
                worker_id=worker_id,
                attempt_number=job.attempt_count,
                status=ExecutionStatus.CLAIMED,
                started_at=now,
                created_at=now,
            )

            self.db.add(execution)
            self.db.commit()
            self.db.refresh(job)

            return job

        except Exception:
            self.db.rollback()
            raise
    def mark_running(self, job: Job):

        try:

            now = datetime.now(timezone.utc)

            job.status = JobStatus.RUNNING
            job.started_at = now
            job.updated_at = now

            execution = self.db.scalar(
            select(JobExecution)
            .where(JobExecution.job_id == job.id)
            .order_by(JobExecution.created_at.desc())
            .limit(1)
        )

            if execution:
                execution.status = ExecutionStatus.RUNNING
                execution.started_at = now

            self.db.commit()
        except Exception:
            self.db.rollback()
        raise
    def mark_failed(self, job: Job):

        try:

            now = datetime.now(timezone.utc)

            job.status = JobStatus.FAILED
            job.updated_at = now

            execution = self.db.scalar(
            select(JobExecution)
            .where(JobExecution.job_id == job.id)
            .order_by(JobExecution.created_at.desc())
            .limit(1)
        )

            if execution:
                execution.status = ExecutionStatus.FAILED
                execution.completed_at = now

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise
    def mark_completed(self, job: Job):

        try:

            now = datetime.now(timezone.utc)

            job.status = JobStatus.COMPLETED
            job.completed_at = now
            job.updated_at = now

            execution = self.db.scalar(
            select(JobExecution)
            .where(JobExecution.job_id == job.id)
            .order_by(JobExecution.created_at.desc())
            .limit(1)
        )

            if execution:
                execution.status = ExecutionStatus.COMPLETED
                execution.completed_at = now

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise