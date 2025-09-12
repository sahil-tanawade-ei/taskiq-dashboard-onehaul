from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.tenant_user_auth_setting_enums import TenantUserAuthSettingTotpState, \
    TenantUserAuthSettingState
from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_user_auth_setting_repository import TenantUserAuthSettingRepository
from app.services.tenant.schemas.get_tenant_user_auth_configs import (
    GetTenantUserAuthConfigsRequest,
    GetTenantUserAuthConfigsResponse
)

class GetTenantUserAuthConfigsCommand(AsyncBaseCommand):
    def __init__(self, request_dto: GetTenantUserAuthConfigsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.auth_setting_repo = TenantUserAuthSettingRepository(db_session=db_session)

    async def execute(self) -> GetTenantUserAuthConfigsResponse:
        auth_settings = await self.auth_setting_repo.find_by("tenant_user_id",self.request_dto.tenant_user_id)
        auth_setting_data = None

        is_user_totp_mandatory = False
        if auth_settings:
            from app.services.tenant.schemas.tenant_user_auth_setting_schema import TenantUserAuthSettingRead
            auth_setting_data = TenantUserAuthSettingRead.model_validate(auth_settings[0])
            is_user_totp_mandatory = auth_setting_data and auth_setting_data.is_totp_tenant_enforced and auth_setting_data.state == TenantUserAuthSettingState.ACTIVE.value

        is_tenant_totp_mandatory = await self.auth_setting_repo.is_tenant_totp_mandatory( self.request_dto.tenant_id)

        return GetTenantUserAuthConfigsResponse(
            tenant_user_id=self.request_dto.tenant_user_id,
            auth_settings=auth_setting_data,
            is_totp_mandatory= is_user_totp_mandatory | is_tenant_totp_mandatory
        )
