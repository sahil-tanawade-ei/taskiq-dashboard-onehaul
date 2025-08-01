from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.sql.selectable import Select
from sqlalchemy import func, or_

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.organization.schemas.organization import OrganizationCreate, OrganizationRead
from app.services.organization.models.organization import Organization


class OrganizationRepository(BaseRepository):
    def \
            __init__(self, db_session):
        super().__init__(db_session, model=Organization)

    async def create_organization(self, dto: OrganizationCreate) -> OrganizationRead:
        try:
            organization = Organization(**dto.to_dict())
            organization = await self.add_and_flush(organization)
            return organization
        except SQLAlchemyError as e:
            raise AppDatabaseError(message="Failed to create organization", details={"error": str(e)})

    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        return query.where(
            or_(
                Organization.legal_name.ilike(f"%{search_query}%"),
                Organization.trade_name.ilike(f"%{search_query}%")
            )
        )
