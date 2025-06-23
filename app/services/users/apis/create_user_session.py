from datetime import datetime
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.global_enums import Platform
from app.constants.enums.user_session_enums import UserSessionAuthMode
from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_schema import BaseSchema
from app.services.users.models.user import User
from app.services.users.models.user_session import UserSession
from app.services.users.repositories.user_repository import UserRepository
from app.services.users.schemas.user_schema import UserSessionCreate


class CreateUserSessionRequest(BaseSchema):
    user_id: int
    auth_mode: UserSessionAuthMode
    platform: Platform
    user_ip: str
    user_agent: dict
    expires_at: datetime | None = None


class CreateUserSessionResponse(BaseSchema):
    session_id: int
    user_id: int
    auth_mode: UserSessionAuthMode
    platform: Platform


class CreateUserSession(BaseApiHandler):
    def __init__(self, request: CreateUserSessionRequest, db_session: AsyncSession):
        self.request = request
        self.db_session = db_session
        self.user_repo = UserRepository(db_session=db_session)

    async def execute(self) -> dict[str, Any]:
        user = await self.__find_user()

        session = await self.__create_session(user)

        return self.__generate_response(session)

    async def __find_user(self) -> User:
        user = await self.user_repo.get_by_id(User, self.request.user_id)

        if user is None:
            raise ValueError("User not found")

        return user

    async def __create_session(self, user: User):
        session_data = {
            "auth_mode": self.request.auth_mode,
            "platform": self.request.platform,
            "user_ip": self.request.user_ip,
            "user_agent": self.request.user_agent,
            "expires_at": self.request.expires_at
        }

        create_session_dto = UserSessionCreate.model_validate(session_data)

        session = await self.user_repo.create_user_session(user=user, dto=create_session_dto)
        return session

    @staticmethod
    def __generate_response(session: UserSession) -> dict[str, Any]:
        return {
            "session_id": session.id,
            "user_id": session.user_id,
            "platform": session.platform
        }
