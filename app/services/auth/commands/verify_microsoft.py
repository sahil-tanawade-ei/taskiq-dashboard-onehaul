from typing import Any
from urllib.request import Request

from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.user_session_enums import UserSessionAuthMode
from app.core.error_handler import AppNotFoundError, AppSerializationError
from app.extensions.base_command import BaseCommand
from app.services.auth.commands.generate_auth_token import (
    GenerateAuthToken,
    GenerateAuthTokenRequest,
)
from app.services.auth.helper.auth_helper import max_session_limit_reached
from app.services.auth.helper.get_user_device_login_info import add_user_session_info
from app.services.auth.schemas.verify_microsoft import VerifyMicrosoftRequest
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.users.commands.create_user_session import (
    CreateUserSession,
    CreateUserSessionRequest,
)
from app.services.users.models.user import User
from app.services.users.repositories.user_repository import UserRepository
from app.services.users.repositories.user_session_repository import UserSessionRepository
from app.utils.microsoft_helper import MicrosoftHelper
from app.utils.password_manager import PasswordManager

microsoft = MicrosoftHelper()


class VerifyMicrosoft(BaseCommand):
    def __init__(self, request_dto: VerifyMicrosoftRequest, db_session: AsyncSession, request: Request):
        self.request_dto = request_dto
        self.request = request
        self.db_session = db_session
        self.user_repo = UserRepository(db_session=db_session)
        self.tenant_user_repo = TenantUserRepository(db_session=db_session)
        self.password_manager = PasswordManager()
        self.user_session_repo = UserSessionRepository(db_session=db_session)

    async def execute(self):
        code = self.request_dto.code

        access_token = microsoft.exchange_code_for_token(code)
        email = await microsoft.get_user_email(access_token)

        user = await self.user_repo.find_by('email', email)

        tenant_user = await self.tenant_user_repo.find_by('user_id', user.id)

        if not user:
            raise AppNotFoundError("User not found")

        request_data = {
            "user_id": user.id,
            "auth_mode": UserSessionAuthMode.SSO,
        }

        request_data = add_user_session_info(request_data, self.request)

        request_data = CreateUserSessionRequest.model_validate(request_data)

        session_data = await CreateUserSession(
            request_data, self.db_session, tenant_user=tenant_user
        ).execute()

        token_data = self._generate_token(session_data, user)

        active_session_counts = await self.user_session_repo.get_user_active_session_counts(
            user_id=user.id)

        is_max_session_limit_reached = max_session_limit_reached(active_session_counts)

        try:
            return {
                "user_id": user.id,
                "access_token": token_data["token"],
                "success": True,
                "tenant_user": {
                    "id": tenant_user.id
                },
                "active_session_counts": active_session_counts,
                "is_max_session_limit_reached": is_max_session_limit_reached
            }
        except Exception as e:
            raise AppSerializationError(f"Failed to generate token or serialize response: {e}") from e

    def _generate_token(self, session: dict[str, Any], user: User) -> dict[str, Any]:
        request_data = {
            "user_id": user.id,
            "user_session_id": session['session_id']
        }

        request_dto = GenerateAuthTokenRequest.model_validate(request_data)
        token_handler = GenerateAuthToken(request=request_dto, db_session=self.db_session)
        return token_handler.execute()
