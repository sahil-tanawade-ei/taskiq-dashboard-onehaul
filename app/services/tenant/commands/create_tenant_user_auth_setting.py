from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_user_auth_setting_repository import (
    TenantUserAuthSettingRepository,
)
from app.services.tenant.schemas.create_tenant_user_auth_setting_schema import (
    CreateTenantUserAuthSettingRequest,
    CreateTenantUserAuthSettingResponse,
)
from app.services.tenant.schemas.tenant_user_auth_setting_schema import TenantUserAuthSettingCreate


class CreateTenantUserAuthSetting(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantUserAuthSettingRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.auth_setting_repo = TenantUserAuthSettingRepository(db_session=db_session)

    async  def execute(self) -> CreateTenantUserAuthSettingResponse:
        create_dto = TenantUserAuthSettingCreate.model_validate(self.request_dto)

        auth_setting = await self.auth_setting_repo.create_auth_setting(
            create_dto=create_dto
        )

        return CreateTenantUserAuthSettingResponse.model_validate(auth_setting)