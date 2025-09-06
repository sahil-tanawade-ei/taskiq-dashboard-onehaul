from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.auth.schemas.verify_tenant_user_totp_auth_schema import VerifyTenantUserTotpAuthRequest, \
    VerifyTenantUserTotpAuthResponse
from app.services.tenant.repositories.tenant_user_auth_setting_repository import TenantUserAuthSettingRepository
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.utils.totp_helper import verify_2fa


class VerifyTenantUserTotpAuth(AsyncBaseCommand):
    def __init__(self, request_dto: VerifyTenantUserTotpAuthRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.tenant_user_repo = TenantUserRepository(db_session=db_session)
        self.auth_setting_repo = TenantUserAuthSettingRepository(db_session=db_session)

    async def execute(self) -> VerifyTenantUserTotpAuthResponse:
        auth_setting = await self.auth_setting_repo.find_by_id(self.request_dto.id)

        response = verify_2fa(secret=auth_setting.totp_secret, topt=self.request_dto.totp)

        return VerifyTenantUserTotpAuthResponse(verified=response)
