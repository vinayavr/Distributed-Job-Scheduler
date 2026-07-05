from __future__ import annotations

import logging
import signal
import time

from sqlalchemy.orm import Session

from app.repositories.queue_repository import QueueRepository
from app.scheduler.queue_engine import QueueEngine
from app.workers.registry import JOB_REGISTRY
from app.workers.heartbeat import HeartbeatService
from backend.app.services import queue_service
from backend.app.services.retry_service import RetryService
logger = logging.getLogger(__name__)


class WorkerService:

    def __init__(
    self,
    db: Session,
    worker_id,
    poll_interval: int = 2,
):

        self.db = db
        self.worker_id = worker_id
        self.poll_interval = poll_interval

        self.queue_engine = QueueEngine(db)

        self.queue_service = queue_service.QueueService(db)

        self.retry_service = RetryService(db)

        self.heartbeat_service = HeartbeatService(
            db=db,
            worker_id=worker_id,
        )

        self.queue_repository = QueueRepository(db)

        self.running = False
    def start(self):

        logger.info("Starting worker %s", self.worker_id)

        self.running = True
        self.heartbeat_service.start()

        signal.signal(signal.SIGINT, self._signal_handler)

        try:
            while self.running:

                self.process_once()

                time.sleep(self.poll_interval)

        except Exception:
            logger.exception("Worker crashed")
            raise

        finally:
            self.shutdown()

    def stop(self):

        logger.info("Stopping worker %s", self.worker_id)

        self.running = False

    def process_once(self):

        queues = self.queue_service.list_active_queues()

        for queue in queues:

            if not self.running:
                break

            job = self.queue_engine.claim_next_job(
                queue.id,
                self.worker_id,
            )

            if job is None:
                continue

            self.execute(job)

    def execute(self, job):

        try:

            self.queue_engine.mark_running(job)

            logger.info(
                "Executing job %s",
                job.id,
            )

            self.execute_job(job)

            self.queue_engine.mark_completed(job)

            logger.info(
                "Completed job %s",
                job.id,
            )

        except Exception:

            logger.exception(
                "Job %s failed",
                job.id,
            )

            self.queue_engine.mark_failed(job)

            self.retry_service.process_failure(job)

    def execute_job(self, job):

        handler = JOB_REGISTRY.get(job.job_type)

        if handler is None:

            raise ValueError(
                f"No handler registered for '{job.name}'"
        )

        return handler(job.payload)

    def shutdown(self):

        if self.running:
            self.running = False

        self.heartbeat_service.stop()

        logger.info(
            "Worker %s shut down gracefully.",
            self.worker_id,
        )


    def _signal_handler(
        self,
        signum,
        frame,
    ):

        logger.info(
            "Received shutdown signal"
        )

        self.stop()