from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.tenant_enums import TenantUserAuthSettingTotpState
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.auth.schemas.setup_totp_auth_configuration import (
    SetupTotpAuthConfigurationRequest,
    SetupTotpAuthConfigurationResponse,
)
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.repositories.tenant_user_auth_setting_repository import (
    TenantUserAuthSettingRepository,
)
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.schemas.tenant_user_auth_setting_schema import (
    TenantUserAuthSettingCreate,
    TenantUserAuthSettingUpdate,
)
from app.utils.totp_helper import setup_2fa


class SetupTotpAuthConfiguration(AsyncBaseCommand):
    def __init__(self, request_dto: SetupTotpAuthConfigurationRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.tenant_user_repo = TenantUserRepository(db_session=db_session)
        self.auth_setting_repo = TenantUserAuthSettingRepository(db_session=db_session)

    async def execute(self) -> SetupTotpAuthConfigurationResponse:
        includes = ["auth_settings", 'user']

        tenant_user = await self.tenant_user_repo.get_associations_by_joinedload(TenantUser,
                                                                                 {"user_id": self.request_dto.user_id},
                                                                                 includes=includes)
        auth_setting = None

        if tenant_user.auth_settings:
            auth_setting = tenant_user.auth_settings[0]

        if auth_setting:
            if auth_setting.totp_state == TenantUserAuthSettingTotpState.COMPLETED.value:
                raise AppValidationError(f"TOTP is already set for the user")

            update_dto = TenantUserAuthSettingUpdate(
                id=auth_setting.id, totp_state=TenantUserAuthSettingTotpState.INITIALIZED)
            auth_setting = await self.auth_setting_repo.update_auth_setting(update_dto)
        else:
            create_dto = TenantUserAuthSettingCreate(tenant_user_id=tenant_user.id,
                                                     tenant_id=tenant_user.tenant_id,
                                                     totp_state=TenantUserAuthSettingTotpState.INITIALIZED,
                                                     )
            auth_setting = await self.auth_setting_repo.create_auth_setting(
                create_dto=create_dto
            )

        totp_secret = await self.auth_setting_repo.get_totp_secret(auth_setting)

        image_base64 = setup_2fa(secret=totp_secret, tenant_name=self.request_dto.tenant_name.capitalize(),
                                 user_email=tenant_user.user.email)

        return SetupTotpAuthConfigurationResponse(totp_key=totp_secret, base64_qr_image_string=image_base64,
                                                  id=auth_setting.id)
