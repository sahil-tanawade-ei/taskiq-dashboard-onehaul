from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.constants.enums.tenant_enums import TenantEntityState, TenantUserFunctionalMappingState
from app.extensions.base_repository import BaseRepository
from app.services.tenant.models.tenant_entity import TenantEntity
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.models.tenant_user_functional_mapping import TenantUserFunctionalMapping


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

    async def find_all_entity_by_tenant_user(self, tenant_user: TenantUser):
        result = await self.db_session.execute(
            select(TenantEntity).join(TenantEntity.tenant_user_functional_mappings).where(
                TenantEntity.state == TenantEntityState.ACTIVE.value,
                TenantUserFunctionalMapping.tenant_user_id == tenant_user.id,
                TenantUserFunctionalMapping.state == TenantUserFunctionalMappingState.ACTIVE.value
            )
        )

        return result.scalars().all()
