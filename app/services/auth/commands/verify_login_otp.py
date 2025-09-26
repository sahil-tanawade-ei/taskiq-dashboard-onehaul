from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.constants.enums.user_session_enums import UserSessionAuthMode
from app.core.error_handler import AppNotFoundError, AppValidationError
from app.extensions.base_command import BaseCommand
from app.services.auth.commands.generate_auth_token import (
    GenerateAuthToken,
    GenerateAuthTokenRequest,
)
from app.services.auth.helper.auth_helper import max_session_limit_reached
from app.services.auth.helper.get_user_device_login_info import add_user_session_info
from app.services.auth.schemas.verify_login_otp import VerifyLoginOtpRequest
from app.services.otp.models.otp import Otp
from app.services.otp.repositories.otp_repository import OtpRepositories
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.users.commands.create_user_session import (
    CreateUserSession,
    CreateUserSessionRequest,
)
from app.services.users.models.user import User
from app.services.users.repositories.user_repository import UserRepository
from app.services.users.repositories.user_session_repository import UserSessionRepository


class VerifyLoginOtp(BaseCommand):
    def __init__(
            self, request_dto: VerifyLoginOtpRequest, db_session: AsyncSession,
            request: Request
    ):
        self.request_dto = request_dto
        self.db_session = db_session
        self.request = request
        self.otp_repo = OtpRepositories(db_session=db_session)
        self.user_repo = UserRepository(db_session=db_session)
        self.tenant_user_repo = TenantUserRepository(db_session=db_session)
        self.user_session_repo = UserSessionRepository(db_session=db_session)

    async def execute(self) -> dict[str, Any]:
        otp = await self.otp_repo.find_by("reference_id", self.request_dto.reference_id)

        if not otp:
            raise AppNotFoundError("OTP not found")

        self.__validate_otp(otp)

        await self.otp_repo.mark_otp_used(otp)

        user = await self.user_repo.find_by("email", otp.contact_value)

        if not user:
            raise AppNotFoundError(f"User not found with email: {otp.contact_value}")

        tenant_user = await self.tenant_user_repo.find_by("user_id", user.id)

        if not tenant_user:
            raise AppNotFoundError(f"Tenant user not found for user with email: {otp.contact_value}")

        if tenant_user and not tenant_user.can_login():
            if tenant_user is None:
                raise AppValidationError("User is not allowed to login")

        session_data = await self.__create_user_session(otp, user, tenant_user)
        token_data = await self.__generate_token(session_data, user, otp)

        active_session_counts = await self.user_session_repo.get_user_active_session_counts(
            user_id=user.id)

        is_max_session_limit_reached = max_session_limit_reached(active_session_counts)

        return {
            "success": True,
            "access_token": token_data["token"],
            "user_id": user.id,
            "tenant_user": {
                "id": tenant_user.id
            },
            "active_session_counts": active_session_counts,
            "is_max_session_limit_reached": is_max_session_limit_reached
        }

    def __validate_otp(self, otp: Otp) -> None:
        if not otp:
            raise AppNotFoundError("OTP not found")
        if str(otp.otp_code) != str(self.request_dto.otp_code):
            raise AppValidationError(
                "Validation failed",
                details={"otp_code": "Invalid OTP code"}
            )
        if otp.is_expired():
            raise AppValidationError(
                "Validation failed",
                details={"otp_code": "OTP has expired"}
            )

    async def __create_user_session(self, otp: Otp, user: User, tenant_user: TenantUser) -> dict[str, Any]:
        headers = self.request.headers or {}

        request_data = {
            "user_id": user.id,
            "auth_mode": UserSessionAuthMode.OTP,
            "platform": otp.platform,
        }

        request_dto_data = add_user_session_info(request_data, self.request)

        request_dto = CreateUserSessionRequest.model_validate(request_dto_data)

        session_handler = CreateUserSession(
            request_dto=request_dto, db_session=self.db_session,
            tenant_user=tenant_user
        )

        return await session_handler.execute()

    async def __generate_token(self, session: dict[str, Any], user: User, otp: Otp) -> dict[str, Any]:
        request_data = {
            "user_id": user.id,
            "user_session_id": session["session_id"],
            "platform": otp.platform,
        }

        request_dto = GenerateAuthTokenRequest.model_validate(request_data)
        token_handler = GenerateAuthToken(request=request_dto, db_session=self.db_session)
        return token_handler.execute()
