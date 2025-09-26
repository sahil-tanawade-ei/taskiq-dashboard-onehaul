from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.tenant_enums import (
    TenantUserAuthSettingState,
    TenantUserAuthSettingTotpState,
)
from app.extensions.base_command import AsyncBaseCommand
from app.services.auth.helper.auth_helper import max_session_limit_reached
from app.services.auth.schemas.verify_tenant_user_totp_auth_schema import (
    VerifyTenantUserTotpAuthRequest,
    VerifyTenantUserTotpAuthResponse,
)
from app.services.tenant.repositories.tenant_user_auth_setting_repository import (
    TenantUserAuthSettingRepository,
)
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.schemas.tenant_user_auth_setting_schema import TenantUserAuthSettingUpdate
from app.services.users.repositories.user_session_repository import UserSessionRepository
from app.utils.totp_helper import verify_2fa


class VerifyTenantUserTotpAuth(AsyncBaseCommand):
    def __init__(self, request_dto: VerifyTenantUserTotpAuthRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.tenant_user_repo = TenantUserRepository(db_session=db_session)
        self.auth_setting_repo = TenantUserAuthSettingRepository(db_session=db_session)
        self.user_session_repo = UserSessionRepository(db_session=db_session)

    async def execute(self) -> VerifyTenantUserTotpAuthResponse:
        query = {"tenant_user_id": self.request_dto.tenant_user_id}

        if self.request_dto.id:
                query["id"] = self.request_dto.id

        auth_setting = await self.auth_setting_repo.find_or_initialized_by(query)
        if not auth_setting:
            raise SQLAlchemyError("Auth setting not found")

        response = verify_2fa(secret=auth_setting.totp_secret, topt=self.request_dto.totp)

        state = None

        if response:
            totp_state = TenantUserAuthSettingTotpState.COMPLETED
            if self.request_dto.state == TenantUserAuthSettingState.INACTIVE.value:
                state = TenantUserAuthSettingState.INACTIVE
            else:
                state = TenantUserAuthSettingState.ACTIVE
        else:
            totp_state = TenantUserAuthSettingTotpState.FAILED

        update_dto = TenantUserAuthSettingUpdate(
            id=auth_setting.id,
            totp_state=totp_state
        )

        if state:
            update_dto.state = state

        await self.auth_setting_repo.update_auth_setting(update_dto=update_dto)

        await self.user_session_repo.verify_totp_user_session(self.request_dto.session_id)

        active_session_counts = await self.user_session_repo.get_user_active_session_counts(
            user_id=self.request_dto.user_id)

        is_max_session_limit_reached = max_session_limit_reached(active_session_counts)

        return VerifyTenantUserTotpAuthResponse(verified=response, active_session_counts= active_session_counts,is_max_session_limit_reached=is_max_session_limit_reached)
