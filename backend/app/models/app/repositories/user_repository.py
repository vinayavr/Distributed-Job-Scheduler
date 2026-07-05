from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.base_repository import BaseRepository


class UserRepository(BaseRepository[User]):
    def __init__(self, db: Session):
        super().__init__(db)

    def create(self, user: User) -> User:
        return self.add(user)

    def get_by_id(self, user_id):
        return self.db.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email)
        return self.db.scalar(stmt)

    def list_users(self):
        stmt = select(User).order_by(User.created_at)
        return self.db.scalars(stmt).all()

    def update(self):
        self.db.flush()

    def delete_user(self, user: User):
        self.delete(user)