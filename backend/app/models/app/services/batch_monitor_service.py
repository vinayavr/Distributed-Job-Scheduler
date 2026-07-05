from __future__ import annotations

import datetime
import logging
import threading
import time

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.job import Job
from app.models.job_batch import JobBatch
from app.utils.enums import JobStatus

logger = logging.getLogger(__name__)


class BatchMonitorService:

    def __init__(
        self,
        db: Session,
        interval: int = 30,
    ):
        self.db = db
        self.interval = interval

        self.running = False
        self.thread = None

    def start(self):

        if self.running:
            return

        self.running = True

        self.thread = threading.Thread(
            target=self._run,
            daemon=True,
        )

        self.thread.start()

        logger.info("Batch Monitor started.")

    def stop(self):

        self.running = False

        if self.thread is not None:
            self.thread.join()

        logger.info("Batch Monitor stopped.")

    def _run(self):

        while self.running:

            try:

                self.sync_batches()

            except Exception:

                logger.exception(
                    "Batch monitor iteration failed."
                )

            time.sleep(self.interval)

    def sync_batches(self):

        try:

            batches = self.db.scalars(
                select(JobBatch).where(
    JobBatch.status != "COMPLETED"
)
            ).all()

            for batch in batches:
                self._sync_batch(batch)

            self.db.commit()

        except Exception:

            self.db.rollback()
            raise

    def _sync_batch(
        self,
        batch: JobBatch,
    ):

        completed = self.db.scalar(
            select(func.count())
            .select_from(Job)
            .where(
                Job.batch_id == batch.id,
                Job.status == JobStatus.COMPLETED,
            )
        )

        failed = self.db.scalar(
            select(func.count())
            .select_from(Job)
            .where(
                Job.batch_id == batch.id,
                Job.status == JobStatus.FAILED,
            )
        )

        cancelled = self.db.scalar(
            select(func.count())
            .select_from(Job)
            .where(
                Job.batch_id == batch.id,
                Job.status == JobStatus.CANCELLED,
            )
        )

        batch.completed_jobs = completed or 0
        batch.failed_jobs = failed or 0
        batch.cancelled_jobs = cancelled or 0
        total = batch.total_jobs or 0

        if total > 0:
            batch.completion_percentage = (
                (batch.completed_jobs / total) * 100
            )
        else:
            batch.completion_percentage = 0
        if batch.completed_jobs == batch.total_jobs:
            batch.status = "COMPLETED"

        elif (
            batch.completed_jobs
            + batch.failed_jobs
            + batch.cancelled_jobs
        ) == batch.total_jobs:
            batch.status = "FINISHED"

        else:
            batch.status = "RUNNING"
        batch.updated_at = datetime.now(time.timezone.utc)