from app.models.queue import Queue
from app.repositories.queue_repository import QueueRepository


class QueueService:

    def __init__(self, queue_repository: QueueRepository):
        self.queue_repository = queue_repository

    def create_queue(self, queue: Queue) -> Queue:
        return self.queue_repository.create(queue)

    def get_queue(self, queue_id):
        return self.queue_repository.get_by_id(queue_id)

    def list_project_queues(self, project_id):
        return self.queue_repository.list_by_project(project_id)

    def list_active_queues(self):
        return self.queue_repository.list_active()

    def pause_queue(self, queue: Queue):
        self.queue_repository.pause(queue)
        self.queue_repository.commit()

    def resume_queue(self, queue: Queue):
        self.queue_repository.resume(queue)
        self.queue_repository.commit()

    def delete_queue(self, queue: Queue):
        self.queue_repository.delete_queue(queue)
        self.queue_repository.commit()