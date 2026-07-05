from __future__ import annotations

import logging
import threading
import time
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.job import Job
from app.models.worker import Worker
from app.utils.enums import JobStatus, WorkerStatus
from backend.app.models import job
from backend.app.scheduler.queue_engine import QueueEngine

logger = logging.getLogger(__name__)


class ReaperService:

    def __init__(
        self,
        db: Session,
        heartbeat_timeout: int = 30,
        interval: int = 30,
    ):
        self.db = db
        self.heartbeat_timeout = heartbeat_timeout
        self.interval = interval
        self.queue_engine = QueueEngine(db)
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

        logger.info("Reaper started.")

    def stop(self):

        self.running = False

        if self.thread is not None:
            self.thread.join()

        logger.info("Reaper stopped.")

    def _run(self):

        while self.running:

            try:

                self.reap()

            except Exception:

                logger.exception(
                    "Reaper iteration failed."
                )

            time.sleep(self.interval)

    def reap(self):

        threshold = (
            datetime.now(timezone.utc)
            - timedelta(seconds=self.heartbeat_timeout)
        )

        stmt = (
            select(Worker)
            .where(
                Worker.last_heartbeat_at < threshold,
                Worker.status == WorkerStatus.ACTIVE,
            )
        )

        dead_workers = self.db.scalars(stmt).all()

        for worker in dead_workers:

            self._recover_worker(worker)

        self.db.commit()

    def _recover_worker(
        self,
        worker: Worker,
    ):

        logger.warning(
            "Worker %s considered dead.",
            worker.worker_name,
        )

        worker.status = WorkerStatus.OFFLINE
        worker.updated_at = datetime.now(timezone.utc)

        stmt = (
            select(Job)
            .where(
                Job.current_worker_id == worker.id,
                Job.status.in_(
                    [
                        JobStatus.CLAIMED,
                        JobStatus.RUNNING,
                    ]
                ),
            )
        )

        jobs = self.db.scalars(stmt).all()

        for job in jobs:

            self._recover_job(job)

    def _recover_job(
        self,
        job: Job,
    ):

        logger.warning(
            "Recovering job %s",
            job.id,
        )

        job.current_worker_id = None
        job.claimed_at = None
        job.updated_at = datetime.now(timezone.utc)
        self.queue_engine.orphan_job(job)