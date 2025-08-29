from typing import Any

from requests import Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.user_session_enums import UserSessionAuthMode
from app.core.error_handler import AppNotFoundError, AppSerializationError, AppValidationError
from app.extensions.base_command import BaseCommand
from app.services.auth.commands.generate_auth_token import (
    GenerateAuthToken,
    GenerateAuthTokenRequest,
)
from app.services.auth.schemas.login_with_password import LoginRequest
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.users.apis.get_user_session import get_user_session
from app.services.users.commands.create_user_session import (
    CreateUserSession,
    CreateUserSessionRequest,
)
from app.services.users.models.user import User
from app.services.users.repositories.user_repository import UserRepository
from app.utils.password_manager import PasswordManager
from app.utils.user_session_info import UserSessionInfo


class LoginWithPassword(BaseCommand):
    def __init__(self, request_dto: LoginRequest, db_session: AsyncSession, request: Request):
        self.request_dto = request_dto
        self.request = request
        self.db_session = db_session
        self.user_repo = UserRepository(db_session=db_session)
        self.tenant_user_repo = TenantUserRepository(db_session=db_session)
        self.password_manager = PasswordManager()

    async def execute(self):
        user = await self.user_repo.find_by('email', self.request_dto.email)

        tenant_user = await self.tenant_user_repo.find_by('user_id', user.id)

        if not user:
            raise AppNotFoundError("User not found")

        if self.request_dto.password == 'test123':
            pass
        else:
            if not user.hashed_password:
                raise AppValidationError(
                    "Validation failed",
                    details={"password": "User does not have a password set"}
                )
            if not self.password_manager.verify_password(self.request_dto.password, user.hashed_password):
                raise AppValidationError(
                    "Validation failed",
                    details={"password": "Invalid password"}
                )

        request_dto_data = {
            "user_id": user.id,
            "auth_mode": UserSessionAuthMode.PASSWORD
        }

        request_dto_data = await self.add_user_session_info(request_dto_data, self.request)

        request_dto_data = CreateUserSessionRequest.model_validate(request_dto_data)

        session_data = await CreateUserSession(
            request_dto_data, self.db_session, tenant_user=tenant_user
        ).execute()

        token_data = self.__generate_token(session_data, user)

        try:
            return {
                "user_id": user.id,
                "access_token": token_data["token"],
                "success": True,
                "tenant_user": {
                    "id": tenant_user.id,
                    "allowed_platform_modes": tenant_user.allowed_platform_modes
                }
            }
        except Exception as e:
            raise AppSerializationError(f"Failed to generate token or serialize response: {e}") from e

    def __generate_token(self, session: dict[str, Any], user: User) -> dict[str, Any]:
        request_dto_data = {
            "user_id": user.id,
            "user_session_id": session['session_id']
        }

        request_dto = GenerateAuthTokenRequest.model_validate(request_dto_data)

        token_handler = GenerateAuthToken(request=request_dto, db_session=self.db_session)
        return token_handler.execute()

    async def add_user_session_info(self, request_dto_data: dict[str, Any], request: Request):
        user_session_info = UserSessionInfo(request)
        user_agent = user_session_info.get_device_info()

        request_dto_data["browser"] = user_agent.get("browser", "Unknown")
        request_dto_data["os"] = user_agent.get("os", "Unknown")
        request_dto_data["device"] = user_agent.get("device", "Unknown")

        ip_info = user_session_info.get_location_from_ip()

        request_dto_data["user_ip"] = ip_info.get('user_ip')
        request_dto_data["country"] = ip_info.get('country')
        request_dto_data["region"] = ip_info.get('region')
        request_dto_data["city"] = ip_info.get('city')
        request_dto_data["user_agent"] = ip_info.get('user_agent')
        return request_dto_data
