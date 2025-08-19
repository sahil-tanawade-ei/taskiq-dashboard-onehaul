from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from starlette.requests import Request

from app.core.error_handler import AppValidationError
from app.core.redis_cache import redis_cache
from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.models.tenant_user_functional_mapping import TenantUserFunctionalMapping
from app.services.tenant.repositories.tenant_user_functional_mapping_repository import (
    TenantUserFunctionalMappingRepository,
)
from app.services.tenant.schemas.tenant_user_functional_mapping import (
    TenantUserFunctionalMappingUpdate,
)
from app.services.tenant.schemas.update_tenant_user_functional_mapping import (
    UpdateTenantUserFunctionalMappingRequest,
    UpdateTenantUserFunctionalMappingResponse,
)
from app.services.users.repositories.user_session_repository import UserSessionRepository


class UpdateTenantUserFunctionalMapping(AsyncBaseCommand):
    def __init__(self, request: Request, request_dto: UpdateTenantUserFunctionalMappingRequest,
                 db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.tenant_entity_user_repo = TenantUserFunctionalMappingRepository(self.db_session)
        self.user_session_repo = UserSessionRepository(db_session=db_session)
        self.functional_mapping_repo = TenantUserFunctionalMappingRepository(db_session=db_session)

    async def execute(self) -> UpdateTenantUserFunctionalMappingResponse:
        tenant_user_mapping = select(TenantUserFunctionalMapping).options(
            selectinload(TenantUserFunctionalMapping.tenant_user)
        ).where(TenantUserFunctionalMapping.id == self.request_dto.id)

        result = await self.functional_mapping_repo.execute_query(tenant_user_mapping)
        tenant_user_mapping = result[0] if result else None

        if not tenant_user_mapping:
            raise AppValidationError("Tenant user functional mapping not found.")

        user_id = tenant_user_mapping.tenant_user.user_id

        cached_key_prefix = f"user:{user_id}:"
        await redis_cache.flush_by_prefix(cached_key_prefix)

        update_dto = TenantUserFunctionalMappingUpdate.model_validate(self.request_dto)

        functional_mapping = await (
            self.tenant_entity_user_repo.
            update_tenant_user_functional_mapping(update_dto=update_dto)
        )

        return UpdateTenantUserFunctionalMappingResponse.model_validate(functional_mapping)
