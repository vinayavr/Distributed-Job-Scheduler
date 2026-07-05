from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.models.dead_letter_job import DeadLetterJob
from app.models.job import Job
from app.models.retry_policy import RetryPolicy
from app.utils.enums import JobStatus, RetryStrategy


class RetryService:

    def __init__(self, db: Session):
        self.db = db

    def process_failure(
        self,
        job: Job,
        retry_policy: RetryPolicy,
        failure_reason: str,
    ) -> bool:

        job.attempt_count += 1

        if job.attempt_count >= job.max_attempts:

            self.move_to_dead_letter(
                job,
                failure_reason,
            )

            return False

        delay = self.calculate_delay(
            job.attempt_count,
            retry_policy,
        )

        job.status = JobStatus.SCHEDULED

        job.scheduled_at = (
            datetime.now(timezone.utc)
            + timedelta(seconds=delay)
        )
        job.updated_at = datetime.now(timezone.utc)
        self.db.commit()

        return True

    def calculate_delay(
        self,
        attempt: int,
        retry_policy: RetryPolicy,
    ) -> float:

        if retry_policy.strategy == RetryStrategy.FIXED:

            delay = retry_policy.initial_delay_seconds

        elif retry_policy.strategy == RetryStrategy.LINEAR:

            delay = (
                retry_policy.initial_delay_seconds
                * attempt
            )

        else:

            delay = (
                retry_policy.initial_delay_seconds
                * (
                    retry_policy.backoff_multiplier
                    ** (attempt - 1)
                )
            )

        if (
            retry_policy.max_delay_seconds
            and delay > retry_policy.max_delay_seconds
        ):
            delay = retry_policy.max_delay_seconds

        return float(delay)

    def move_to_dead_letter(
        self,
        job: Job,
        reason: str,
    ):

        job.status = JobStatus.DEAD_LETTERED
        job.updated_at = datetime.now(timezone.utc)
        dlq = DeadLetterJob(
            job_id=job.id,
            job_execution_id=None,
            failure_reason=reason,
            moved_at=datetime.now(timezone.utc),
        )

        self.db.add(dlq)

        self.db.commit()