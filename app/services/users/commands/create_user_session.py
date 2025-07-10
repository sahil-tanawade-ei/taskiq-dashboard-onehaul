from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.global_enums import Platform
from app.extensions.base_command import BaseCommand
from app.services.users.models.user import User
from app.services.users.models.user_session import UserSession
from app.services.users.repositories.user_repository import UserRepository
from app.services.users.repositories.user_session_repository import UserSessionRepository
from app.services.users.schemas.create_user_session import CreateUserSessionRequest
from app.services.users.schemas.user_schema import UserSessionCreate


class CreateUserSession(BaseCommand):
    def __init__(self, request_dto: CreateUserSessionRequest, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.user_repo = UserRepository(db_session=db_session)
        self.user_session_repo = UserSessionRepository(db_session=db_session)

    async def execute(self) -> dict[str, Any]:
        user = await self.__find_user()

        session = await self.__create_session(user)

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

    @staticmethod
    def __generate_response(session: UserSession) -> dict[str, Any]:
        return {
            "session_id": session.id,
            "user_id": session.user_id,
            "platform": session.platform
        }
