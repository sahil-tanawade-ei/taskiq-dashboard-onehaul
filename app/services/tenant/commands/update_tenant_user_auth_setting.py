from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_user_auth_setting_repository import (
    TenantUserAuthSettingRepository,
)
from app.services.tenant.schemas.tenant_user_auth_setting_schema import TenantUserAuthSettingUpdate
from app.services.tenant.schemas.update_tenant_user_auth_settings_schema import (
    UpdateTenantUserAuthSettingRequest,
    UpdateTenantUserAuthSettingResponse,
)


class UpdateTenantUserAuthSetting(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateTenantUserAuthSettingResponse, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.auth_setting_repo = TenantUserAuthSettingRepository(db_session=db_session)

    async def execute(self):
        update_dto = TenantUserAuthSettingUpdate.model_validate(self.request_dto)

        auth_setting = await self.auth_setting_repo.update_auth_setting(
            update_dto=update_dto
        )

        return UpdateTenantUserAuthSettingRequest.model_validate(auth_setting)
