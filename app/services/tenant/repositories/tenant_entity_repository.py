from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.constants.enums.tenant_enums import TenantEntityState, TenantUserFunctionalMappingState
from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.tenant.models.tenant_entity import TenantEntity
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.models.tenant_user_functional_mapping import TenantUserFunctionalMapping
from app.services.tenant.models.tenant_entity_branch import TenantEntityBranch
from app.services.tenant.schemas.tenant_entity import TenantEntityCreate, TenantEntityRead
from app.services.tenant.schemas.update_tenant_entity_branch_schema import UpdateTenantEntityBranchRequest, UpdateTenantEntityBranchResponse


class TenantEntityRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantEntity)

    async def create(self, create_dto: TenantEntityCreate) -> TenantEntityRead:
        try:
            tenant_entity = TenantEntity(**create_dto.to_dict())
            tenant_entity = await self.add_and_flush(tenant_entity)
            return TenantEntityRead.model_validate(tenant_entity)
        except SQLAlchemyError as e:
            raise AppDatabaseError("Failed to create tenant entity") from e

    @staticmethod
    def apply_search_query_filter(query, search_query: str):
        if search_query:
            return query.where(
                TenantEntity.short_name.ilike(f"%{search_query}%") |
                TenantEntity.legal_name.ilike(f"%{search_query}%")
            )
        return query

    @staticmethod

    def apply_tenant_user_id_filter(query, tenant_user_id: int):
        if tenant_user_id:
            return query.join(TenantEntity.tenant_user_functional_mappings).where(
                TenantUserFunctionalMapping.tenant_user_id == tenant_user_id,
                TenantUserFunctionalMapping.state == TenantUserFunctionalMappingState.ACTIVE.value
            )
        return query

    @staticmethod

    def apply_platform_mode_filter(query, platform_mode: str):

        if platform_mode:
            return query.join(TenantEntity.tenant_user_functional_mappings).where(
                TenantUserFunctionalMapping.platform_mode == platform_mode,
                TenantUserFunctionalMapping.state == TenantUserFunctionalMappingState.ACTIVE.value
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

    async def update(self, update_dto):
        try:
            entity = await self.find_by_id(update_dto.id)
            if not entity:
                raise AppDatabaseError(f"TenantEntity with id {update_dto.id} not found")
            update_data = update_dto.to_dict()
            for field, value in update_data.items():
                if field != "id" and value is not None:
                    setattr(entity, field, value)
            await self.db_session.flush()
            return TenantEntityRead.model_validate(entity)
        except SQLAlchemyError as e:
            raise AppDatabaseError("Failed to update tenant entity") from e


