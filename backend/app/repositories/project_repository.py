from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.project import Project
from app.repositories.base_repository import BaseRepository


class ProjectRepository(BaseRepository[Project]):
    def __init__(self, db: Session):
        super().__init__(db)

    def create(self, project: Project) -> Project:
        return self.add(project)

    def get_by_id(self, project_id):
        return self.db.get(Project, project_id)

    def get_by_name(
        self,
        organization_id,
        project_name: str,
    ) -> Project | None:
        stmt = (
            select(Project)
            .where(
                Project.organization_id == organization_id,
                Project.name == project_name,
            )
        )
        return self.db.scalar(stmt)

    def list_by_organization(
        self,
        organization_id,
    ):
        stmt = (
            select(Project)
            .where(
                Project.organization_id == organization_id
            )
            .order_by(Project.created_at)
        )
        return self.db.scalars(stmt).all()

    def update(self):
        self.db.flush()

    def delete_project(
        self,
        project: Project,
    ):
        self.delete(project)