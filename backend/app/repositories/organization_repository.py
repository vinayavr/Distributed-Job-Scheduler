from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.organization import Organization
from app.models.organization_member import OrganizationMember
from app.repositories.base_repository import BaseRepository


class OrganizationRepository(BaseRepository[Organization]):
    def __init__(self, db: Session):
        super().__init__(db)

    def create(self, organization: Organization) -> Organization:
        return self.add(organization)

    def get_by_id(self, organization_id):
        return self.db.get(Organization, organization_id)

    def get_by_name(self, name: str) -> Organization | None:
        stmt = select(Organization).where(
            Organization.name == name
        )
        return self.db.scalar(stmt)

    def list_organizations(self):
        stmt = (
            select(Organization)
            .order_by(Organization.created_at)
        )
        return self.db.scalars(stmt).all()

    def list_members(self, organization_id):
        stmt = (
            select(OrganizationMember)
            .where(
                OrganizationMember.organization_id == organization_id
            )
        )
        return self.db.scalars(stmt).all()

    def update(self):
        self.db.flush()

    def delete_organization(
        self,
        organization: Organization,
    ):
        self.delete(organization)