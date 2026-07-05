from app.models.job import Job
from app.repositories.job_repository import JobRepository


class JobService:

    def __init__(self, job_repository: JobRepository):
        self.job_repository = job_repository

    def create_job(self, job: Job):
        return self.job_repository.create(job)

    def enqueue_job(self, job: Job):
        self.job_repository.enqueue(job)
        self.job_repository.commit()

    def get_job(self, job_id):
        return self.job_repository.get_by_id(job_id)

    def list_queue_jobs(self, queue_id):
        return self.job_repository.list_by_queue(queue_id)

    def mark_running(self, job):
        self.job_repository.mark_running(job)
        self.job_repository.commit()

    def mark_completed(self, job):
        self.job_repository.mark_completed(job)
        self.job_repository.commit()

    def mark_failed(self, job):
        self.job_repository.mark_failed(job)
        self.job_repository.commit()

    def cancel_job(self, job):
        self.job_repository.mark_cancelled(job)
        self.job_repository.commit()
        