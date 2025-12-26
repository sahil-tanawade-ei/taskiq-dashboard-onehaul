from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppValidationError
from app.core.redis_cache import redis_cache
from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.commands.check_tenant_user_functional_mapping import (
    CheckTenantUserFunctionalMapping,
)
from app.services.tenant.commands.create_tenant_user_role import CreateTenantUserRole
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.repositories.tenant_entity_branch_repository import (
    TenantEntityBranchRepository,
)
from app.services.tenant.repositories.tenant_product_unit_repository import (
    TenantProductUnitsRepository,
)
from app.services.tenant.repositories.tenant_user_functional_mapping_repository import (
    TenantUserFunctionalMappingRepository,
)
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.schemas.check_tenant_user_functional_mapping import (
    CheckTenantUserFunctionalMappingRequest,
)
from app.services.tenant.schemas.create_tenant_user_functional_mapping import (
    CreateTenantUserFunctionalMappingRequest,
    CreateTenantUserFunctionalMappingResponse,
)
from app.services.tenant.schemas.create_tenant_user_role import CreateTenantUserRoleRequest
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
        self.tenant_product_unit_repo = TenantProductUnitsRepository(db_session=db_session)

    async def execute(self) -> CreateTenantUserFunctionalMappingResponse:
        tenant_user = await self._validate_tenant_user_exists_and_scope()

        functional_mapping_exist = await self._check_functional_mapping(tenant_user)

        if functional_mapping_exist:
            raise AppValidationError(details={"functional_mapping": "already exists"})

        create_dto = TenantUserFunctionalMappingCreate.model_validate(self.request_dto)

        functional_mapping = await self._create_functional_mapping(create_dto)

        tenant_product_seat_id = await self._get_product_seat_id()

        await self._create_roles(tenant_product_seat_id, tenant_user)

        await self._mark_onboarding_and_flush_cache(tenant_user)

        return CreateTenantUserFunctionalMappingResponse.model_validate(functional_mapping)

    async def _validate_tenant_user_exists_and_scope(self):
        tenant_user = await self.tenant_user_repo.find_by_id(self.request_dto.tenant_user_id)
        if tenant_user is None:
            raise AppValidationError(f"Tenant user with ID {self.request_dto.tenant_user_id} does not exist.")

        if (tenant_user.is_exclusive and tenant_user.exclusive_entity_id and
                tenant_user.exclusive_entity_id != self.request_dto.tenant_entity_id):
            raise AppValidationError(
                details={
                    'tenant_entity_id': "Tenant user is exclusive to a different entity. Cannot create functional mapping."
                }
            )

        return tenant_user

    async def _create_functional_mapping(self, create_dto: TenantUserFunctionalMappingCreate):
        return await self.functional_mapping_repo.create_tenant_user_functional_mapping(
            create_dto=create_dto
        )

    async def _get_product_seat_id(self) -> int | None:
        if not self.request_dto.tenant_product_unit_id:
            return None

        tenant_product_unit = await self.tenant_product_unit_repo.find_by_id(
            self.request_dto.tenant_product_unit_id
        )

        if tenant_product_unit is None:
            return None

        return getattr(tenant_product_unit, "tenant_product_seat_id", None)

    async def _create_roles(self, tenant_product_seat_id: int | None, tenant_user):
        for role in self.request_dto.tenant_user_roles or []:
            for oh_role_id in role.oh_role_ids:
                role_request = CreateTenantUserRoleRequest.model_validate(
                    {
                        "tenant_user_id": self.request_dto.tenant_user_id,
                        "user_id": tenant_user.user_id,
                        "tenant_entity_id": self.request_dto.tenant_entity_id,
                        "tenant_entity_branch_id": self.request_dto.tenant_entity_branch_id,
                        "tenant_product_seat_id": tenant_product_seat_id,
                        "tenant_product_unit_id": self.request_dto.tenant_product_unit_id,
                        "oh_role_id": oh_role_id,
                        "data_scope": role.data_scope,
                        "role_function": role.role_function,
                        "reporting_manager_id": role.reporting_manager_id,
                        "platform_mode": self.request_dto.platform_mode,
                    }
                )

                await CreateTenantUserRole(db_session=self.db_session, request_dto=role_request).run()

    async def _mark_onboarding_and_flush_cache(self, tenant_user):
        await self.tenant_user_repo.mark_onboarding_completed(tenant_user)

        cached_key_prefix = f"user:{tenant_user.user_id}:"
        await redis_cache.flush_by_prefix(cached_key_prefix)

    async def _check_functional_mapping(self, tenant_user: TenantUser) -> bool:
        dto = CheckTenantUserFunctionalMappingRequest.model_validate(self.request_dto.to_dict())

        mapping_check = await CheckTenantUserFunctionalMapping(
            db_session=self.db_session, request_dto=dto
        ).run()

        return mapping_check.mapping_exist
