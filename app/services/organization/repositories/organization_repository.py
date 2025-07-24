
from sqlalchemy import Select, or_
from sqlalchemy.ext.asyncio import AsyncSession


from app.extensions.base_repository import BaseRepository
from app.services.organization.models.organization import Organization


class OrganizationRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=Organization)
        self.db_session = db_session

    @staticmethod

    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        return query.where(
            or_(
                Organization.legal_name.ilike(f"%{search_query}%"),
                Organization.trade_name.ilike(f"%{search_query}%"),
            )
        )

