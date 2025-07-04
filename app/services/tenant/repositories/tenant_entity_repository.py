from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

from app.extensions.base_repository import BaseRepository
from app.services.tenant.models.tenant_entity import TenantEntity


class TenantEntityRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantEntity)

    @staticmethod
    def apply_search_query_filter(query, search_query: str):
        if search_query:
            return query.where(
                TenantEntity.short_name.ilike(f"%{search_query}%") |
                TenantEntity.legal_name.ilike(f"%{search_query}%")
            )
        return query
