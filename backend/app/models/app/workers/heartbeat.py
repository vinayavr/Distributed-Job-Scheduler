from __future__ import annotations

import logging
import threading
import time
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.worker import Worker
from app.models.worker_heartbeat import WorkerHeartbeat
from backend.app.repositories.worker_repository import WorkerRepository

logger = logging.getLogger(__name__)


class HeartbeatService:

    def __init__(
        self,
        db: Session,
        worker_id,
        interval: int = 5,
    ):
        self.db = db
        self.worker_id = worker_id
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

        logger.info(
            "Heartbeat service started."
        )

    def stop(self):

        self.running = False

        if self.thread is not None:
            self.thread.join()

        logger.info(
            "Heartbeat service stopped."
        )

    def _run(self):

        while self.running:

            try:

                self.send_heartbeat()

            except Exception:

                logger.exception(
                    "Heartbeat failed."
                )

            time.sleep(self.interval)

    def send_heartbeat(self):

        worker = self.db.get(
            Worker,
            self.worker_id,
        )

        if worker is None:
            return

        now = datetime.now(timezone.utc)

        WorkerRepository.update_last_heartbeat()

        heartbeat = WorkerHeartbeat(
            worker_id=self.worker_id,
            heartbeat_at=now,
        )

        self.db.add(heartbeat)

        self.db.commit()