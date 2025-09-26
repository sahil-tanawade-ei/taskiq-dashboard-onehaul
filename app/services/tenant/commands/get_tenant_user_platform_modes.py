from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.global_enums import PlatformModes
from app.core.error_handler import AppNotFoundError
from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_user_functional_mapping_repository import (
    TenantUserFunctionalMappingRepository,
)
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository


class GetTenantUserPlatformModes(AsyncBaseCommand):
    def __init__(self, tenant_user_id: int, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False)
        self.tenant_user_id = tenant_user_id
        self.tenant_user_repo = TenantUserRepository(db_session=db_session)
        self.functional_mapping_repo = TenantUserFunctionalMappingRepository(db_session=db_session)

    async def execute(self) -> list[str]:
        tenant_user = await self.tenant_user_repo.find_by("id", self.tenant_user_id)

        if not tenant_user:
            raise AppNotFoundError(f"Tenant user with ID {self.tenant_user_id} not found.")

        platform_modes: list[PlatformModes] = tenant_user.allowed_platform_modes or []

        response_modes: list[PlatformModes] = []

        if PlatformModes.LOGISTICS.value in platform_modes:
            if await self.functional_mapping_repo.active_mapping_exists(self.tenant_user_id):
                response_modes.append(PlatformModes.LOGISTICS)

        if PlatformModes.ADMIN_CENTER.value in platform_modes:
            response_modes.append(PlatformModes.ADMIN_CENTER)

        if PlatformModes.LOGISTICS.value in platform_modes and PlatformModes.LOGISTICS.value not in [mode.value for mode in response_modes]:
            response_modes.append(PlatformModes.LOGISTICS)

        if PlatformModes.ANALYTICS.value in platform_modes:
            response_modes.append(PlatformModes.ANALYTICS)

        return list({mode.value for mode in response_modes})
