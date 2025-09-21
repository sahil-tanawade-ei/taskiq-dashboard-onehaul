from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.tenant_enums import TenantUserAuthSettingState
from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.commands.create_tenant_user_auth_setting import CreateTenantUserAuthSetting
from app.services.tenant.repositories.tenant_preference_repository import TenantPreferenceRepository
from app.services.tenant.repositories.tenant_user_auth_setting_repository import (
    TenantUserAuthSettingRepository,
)
from app.services.tenant.schemas.create_tenant_user_auth_setting_schema import (
    CreateTenantUserAuthSettingRequest,
)
from app.services.tenant.schemas.set_tenant_totp_configs_schema import (
    SetTenantTotpConfigsRequest,
    SetTenantTotpConfigsResponse,
)
from app.services.tenant.schemas.tenant_preference_schema import TenantPreferenceUpsert


class SetTenantTotpConfigs(AsyncBaseCommand):
    def __init__(self, request_dto: SetTenantTotpConfigsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_preference_repo = TenantPreferenceRepository(db_session=db_session)
        self.tenant_ = TenantUserAuthSettingRepository()
        self.tenant_user_auth_setting_repo = TenantUserAuthSettingRepository(db_session=db_session)
    async def execute(self) -> SetTenantTotpConfigsResponse:
        tenant_preference = self.request_dto.tenant_preference

        tenant_id = self.request_dto.tenant_id

        await self.tenant_user_auth_setting_repo.reset_totp_flags_for_tenant(tenant_id=tenant_id)

        if tenant_preference:
            tenant_preference.tenant_id = tenant_id
            tenant_preference_dto = TenantPreferenceUpsert.model_validate(tenant_preference)
            await self.tenant_preference_repo.upsert_tenant_preference(upsert_dto=tenant_preference_dto)

        if self.request_dto.mandatory_totp_tenant_user_ids:
            for tenant_user_id in self.request_dto.mandatory_totp_tenant_user_ids:
                auth_setting_request = CreateTenantUserAuthSettingRequest(
                    tenant_user_id=tenant_user_id,
                    tenant_id=tenant_id,
                    state=TenantUserAuthSettingState.ACTIVE,
                    is_totp_mandatory=True
                )

                create_command = CreateTenantUserAuthSetting(
                    request_dto=auth_setting_request,
                    db_session=self.db_session
                )

                await create_command.execute()

        if self.request_dto.excluded_totp_tenant_user_ids:
            for tenant_user_id in self.request_dto.excluded_totp_tenant_user_ids:
                auth_setting_request = CreateTenantUserAuthSettingRequest(
                    tenant_user_id=tenant_user_id,
                    tenant_id=tenant_id,
                    state=TenantUserAuthSettingState.INACTIVE,
                    is_totp_exempted=True
                )

                create_command = CreateTenantUserAuthSetting(
                    request_dto=auth_setting_request,
                    db_session=self.db_session
                )

                await create_command.execute()

        return SetTenantTotpConfigsResponse(message="TOTP configurations have been updated successfully")
