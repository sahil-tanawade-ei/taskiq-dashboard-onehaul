from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_entity_branch_repository import (
    TenantEntityBranchRepository,
)
from app.core.redis_cache import redis_cache

from app.services.tenant.repositories.tenant_user_functional_mapping_repository import (
    TenantUserFunctionalMappingRepository,
)
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.schemas.create_tenant_user_functional_mapping import (
    CreateTenantUserFunctionalMappingRequest,
    CreateTenantUserFunctionalMappingResponse,
)
from app.services.tenant.schemas.tenant_user_functional_mapping import (
    TenantUserFunctionalMappingCreate,
)


class CreateTenantUserFunctionalMapping(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantUserFunctionalMappingRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.functional_mapping_repo = TenantUserFunctionalMappingRepository(db_session=db_session)
        self.tenant_user_repo = TenantUserRepository(db_session=db_session)
        self.tenant_entity_branch_repo = TenantEntityBranchRepository(db_session=db_session)

    async def execute(self) -> CreateTenantUserFunctionalMappingResponse:
        tenant_user = await self.tenant_user_repo.find_by_id(self.request_dto.tenant_user_id)

        if tenant_user is None:
            raise AppValidationError(f"Tenant user with ID {self.request_dto.tenant_user_id} does not exist.")

        if tenant_user.is_exclusive and tenant_user.exclusive_entity_id and tenant_user.exclusive_entity_id != self.request_dto.tenant_entity_id:
            raise AppValidationError(
                details={
                    'tenant_entity_id': "Tenant user is exclusive to a different entity. Cannot create functional mapping."}
            )

        create_dto = TenantUserFunctionalMappingCreate.model_validate(self.request_dto)

        if not create_dto.tenant_entity_branch_id:
            branch = await self.tenant_entity_branch_repo.get_first_tenant_entity_branch(tenant_id=create_dto.tenant_id,
                                                                                         tenant_entity_id=create_dto.tenant_entity_id)
            create_dto.tenant_entity_branch_id = branch.id




        functional_mapping = await self.functional_mapping_repo.create_tenant_user_functional_mapping(
            create_dto=create_dto
        )

        if functional_mapping is None:
            raise AppValidationError("Failed to create tenant user functional mapping.")

        await self.tenant_user_repo.mark_onboarding_completed(tenant_user)

        cached_key_prefix = f"user:{tenant_user.user_id}:"
        await redis_cache.flush_by_prefix(cached_key_prefix)

        return CreateTenantUserFunctionalMappingResponse.model_validate(functional_mapping)
