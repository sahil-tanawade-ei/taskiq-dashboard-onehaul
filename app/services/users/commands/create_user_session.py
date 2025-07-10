from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.constants.enums.global_enums import Platform
from app.constants.enums.tenant_enums import TenantUserPlatformModes
from app.extensions.base_command import BaseCommand
from app.services.tenant.models.tenant_user import TenantUser
from app.services.users.models.user import User
from app.services.users.models.user_session import UserSession
from app.services.users.repositories.user_repository import UserRepository
from app.services.users.repositories.user_session_repository import UserSessionRepository
from app.services.users.schemas.create_user_session import CreateUserSessionRequest
from app.services.users.schemas.user_schema import UserSessionCreate


class CreateUserSession(BaseCommand):
    def __init__(
            self, request_dto: CreateUserSessionRequest, db_session: AsyncSession,
            tenant_user: TenantUser
    ):
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_user = tenant_user
        self.user_repo = UserRepository(db_session=db_session)
        self.user_session_repo = UserSessionRepository(db_session=db_session)

    async def execute(self) -> dict[str, Any]:
        user = await self.__find_user()

        session = await self.__create_session(user)

        await self.__create_user_session_mapping(session, self.tenant_user)

        return self.__generate_response(session)

    async def __find_user(self) -> User:
        user = await self.user_repo.find_by_id(self.request_dto.user_id)

        if user is None:
            raise ValueError("User not found")

        return user

    async def __create_session(self, user: User):
        session_data = {
            "auth_mode": self.request_dto.auth_mode,
            "platform": Platform.TENANT,
            "user_ip": self.request_dto.user_ip,
            "user_agent": self.request_dto.user_agent,
            "expires_at": self.request_dto.expires_at
        }

        create_session_dto = UserSessionCreate.model_validate(session_data)

        session = await self.user_session_repo.create_user_session(user=user, dto=create_session_dto)
        return session

    async def __create_user_session_mapping(
            self, session: UserSession, tenant_user: TenantUser
    ) -> None:

        allowed_platform_modes = tenant_user.allowed_platform_modes or []

        if TenantUserPlatformModes.ADMIN_CENTER.value in allowed_platform_modes:
            platform_mode = TenantUserPlatformModes.ADMIN_CENTER.value
        elif TenantUserPlatformModes.LOGISTICS.value in allowed_platform_modes:
            platform_mode = TenantUserPlatformModes.LOGISTICS.value
        else:
            platform_mode = TenantUserPlatformModes.ANALYTICS.value

        await self.user_session_repo.create_user_session_mapping(
            user_session=session,
            payload={
                "platform_mode": platform_mode
            }
        )

    @staticmethod
    def __generate_response(session: UserSession) -> dict[str, Any]:
        return {
            "session_id": session.id,
            "user_id": session.user_id,
            "platform": session.platform
        }
