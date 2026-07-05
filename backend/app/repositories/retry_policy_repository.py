from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.retry_policy import RetryPolicy
from app.repositories.base_repository import BaseRepository


class RetryPolicyRepository(BaseRepository[RetryPolicy]):
    def __init__(self, db: Session):
        super().__init__(db)

    def create(
        self,
        retry_policy: RetryPolicy,
    ) -> RetryPolicy:
        return self.add(retry_policy)

    def get_by_id(
        self,
        retry_policy_id,
    ):
        return self.db.get(
            RetryPolicy,
            retry_policy_id,
        )

    def get_by_name(
        self,
        name: str,
    ) -> RetryPolicy | None:
        stmt = (
            select(RetryPolicy)
            .where(RetryPolicy.name == name)
        )
        return self.db.scalar(stmt)

    def list_retry_policies(self):
        stmt = (
            select(RetryPolicy)
            .order_by(RetryPolicy.name)
        )
        return self.db.scalars(stmt).all()

    def update(self):
        self.db.flush()

    def delete_retry_policy(
        self,
        retry_policy: RetryPolicy,
    ):
        self.delete(retry_policy)
