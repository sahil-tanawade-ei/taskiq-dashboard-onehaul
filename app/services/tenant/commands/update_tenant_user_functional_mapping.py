from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.constants.enums.tenant_enums import TenantUserRoleState
from app.core.error_handler import AppValidationError
from app.core.redis_cache import redis_cache
from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.commands.create_tenant_user_role import CreateTenantUserRole
from app.services.tenant.models.tenant_user_functional_mapping import TenantUserFunctionalMapping
from app.services.tenant.repositories.tenant_product_unit_repository import (
    TenantProductUnitsRepository,
)
from app.services.tenant.repositories.tenant_user_functional_mapping_repository import (
    TenantUserFunctionalMappingRepository,
)
from app.services.tenant.repositories.tenant_user_role_repository import TenantUserRoleRepository
from app.services.tenant.schemas.create_tenant_user_role import CreateTenantUserRoleRequest
from app.services.tenant.schemas.tenant_user_functional_mapping import (
    TenantUserFunctionalMappingUpdate,
)
from app.services.tenant.schemas.update_tenant_user_functional_mapping import (
    UpdateTenantUserFunctionalMappingRequest,
    UpdateTenantUserFunctionalMappingResponse,
)
from app.services.users.repositories.user_session_repository import UserSessionRepository


class UpdateTenantUserFunctionalMapping(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateTenantUserFunctionalMappingRequest,
                 db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.tenant_entity_user_repo = TenantUserFunctionalMappingRepository(self.db_session)
        self.user_session_repo = UserSessionRepository(db_session=db_session)
        self.functional_mapping_repo = TenantUserFunctionalMappingRepository(db_session=db_session)
        self.tenant_user_role_repo = TenantUserRoleRepository(db_session=db_session)
        self.tenant_product_unit_repo = TenantProductUnitsRepository(db_session=db_session)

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

        await self.update_tenant_user_roles(tenant_user_mapping)

        update_dto = TenantUserFunctionalMappingUpdate.model_validate(self.request_dto)

        functional_mapping = await (
            self.tenant_entity_user_repo.
            update_tenant_user_functional_mapping(update_dto=update_dto)
        )

        return UpdateTenantUserFunctionalMappingResponse.model_validate(functional_mapping)

    async def update_tenant_user_roles(self, tenant_user_mapping: TenantUserFunctionalMapping) -> None:
        existing_tenant_user_roles = await self.tenant_user_role_repo.find_multiples(
            {
                "tenant_user_id": tenant_user_mapping.tenant_user_id,
                "platform_mode": tenant_user_mapping.platform_mode,
                "tenant_entity_id": tenant_user_mapping.tenant_entity_id,
                "tenant_entity_branch_id": tenant_user_mapping.tenant_entity_branch_id,
                "tenant_product_unit_id": tenant_user_mapping.tenant_product_unit_id,
                "state": TenantUserRoleState.ACTIVE.value,
            }
        )

        for existing_tenant_user_role in existing_tenant_user_roles:
            await self.tenant_user_role_repo.deactivate_tenant_user_role(existing_tenant_user_role)

        tenant_product_seat_id = await self._get_product_seat_id(tenant_user_mapping)

        await self._create_roles(tenant_product_seat_id, tenant_user_mapping)

    async def _create_roles(
            self, tenant_product_seat_id: int | None,
            tenant_user_mapping: TenantUserFunctionalMapping
    ) -> None:
        for role in self.request_dto.tenant_user_roles or []:
            for oh_role_id in role.oh_role_ids:
                role_request = CreateTenantUserRoleRequest.model_validate(
                    {
                        "tenant_user_id": tenant_user_mapping.tenant_user_id,
                        "user_id": tenant_user_mapping.tenant_user.user_id,
                        "tenant_entity_id": tenant_user_mapping.tenant_entity_id,
                        "tenant_entity_branch_id": tenant_user_mapping.tenant_entity_branch_id,
                        "tenant_product_seat_id": tenant_product_seat_id,
                        "tenant_product_unit_id": tenant_user_mapping.tenant_product_unit_id,
                        "oh_role_id": oh_role_id,
                        "data_scope": role.data_scope,
                        "reporting_manager_id": role.reporting_manager_id,
                        "platform_mode": tenant_user_mapping.platform_mode,
                    }
                )

                await CreateTenantUserRole(db_session=self.db_session, request_dto=role_request).run()

    async def _get_product_seat_id(self, tenant_user_mapping: TenantUserFunctionalMapping) -> int | None:
        if not tenant_user_mapping.tenant_product_unit_id:
            return None

        tenant_product_unit = await self.tenant_product_unit_repo.find_by_id(
            tenant_user_mapping.tenant_product_unit_id
        )

        if tenant_product_unit is None:
            return None

        return getattr(tenant_product_unit, "tenant_product_seat_id", None)
