from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.global_enums import Platform
from app.constants.enums.otp_enums import ContactType, Purpose
from app.core.error_handler import AppNotFoundError, AppValidationError
from app.extensions.base_command import BaseCommand
from app.services.auth.schemas.send_login_otp import SendLoginOtpRequest
from app.services.otp.commands.send_otp import SendOtp
from app.services.otp.schemas.send_otp import SendOtpRequest
from app.services.tenant.repositories.tenant_repository import TenantRepository
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.users.repositories.user_repository import UserRepository


class SendLoginOtp(BaseCommand):
    def __init__(self, db_session: AsyncSession, request: SendLoginOtpRequest):
        self.request = request
        self.db_session = db_session
        self.tenant_repo = TenantRepository(db_session=db_session)
        self.tenant_user_repo = TenantUserRepository(db_session=db_session)
        self.user_repo = UserRepository(db_session=db_session)

    async def execute(self) -> dict[str, Any]:
        await self.__validate_platform()

        user = await self.user_repo.find_by('email', str(self.request.email))

        if user is None:
            raise AppNotFoundError(f"User with email {self.request.email} does not exist.")

        tenant_user = await self.tenant_user_repo.find_by('user_id', user.id)

        if tenant_user is None:
            raise AppNotFoundError(f"Tenant user for email {self.request.email} does not exist.")

        send_otp_data = {
            "contact_type": ContactType.EMAIL,
            "contact_value": str(self.request.email),
            "purpose": Purpose.LOGIN,
            "platform": Platform.TENANT
        }

        response = await SendOtp(
            db_session=self.db_session, request=SendOtpRequest.model_validate(send_otp_data)
        ).execute()
        return response

    async def __validate_platform(self):
        if self.request.platform != Platform.TENANT:
            raise AppValidationError(
                f"Invalid platform: {self.request.platform.value}. Only Tenant Admin platform is supported.")
