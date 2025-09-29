from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppNotFoundError
from app.extensions.base_command import BaseCommand
from app.services.auth.schemas.logout import LogoutRequest
from app.services.users.repositories.user_repository import UserRepository
from app.services.users.repositories.user_session_repository import UserSessionRepository


class LogoutCommand(BaseCommand):
    def __init__(self, request_dto: LogoutRequest, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.user_session_repo = UserSessionRepository(db_session=db_session)
        self.user_repo = UserRepository(db_session=db_session)
        self.user = None
        self.user_session = None

    async def validate_request(self):
        self.user = await self.user_repo.find_by_id(self.request_dto.user_id)

        if not self.user:
            raise AppNotFoundError("User not found")

        self.user_session = await self.user_session_repo.find_active_user_session_by_user(
            user=self.user, user_session_id=self.request_dto.user_session_id
        )

        if not self.user_session:
            raise AppNotFoundError("User session not found or inactive")

    async def execute(self) -> dict[str, Any]:
        await super().execute()

        await self._invalidate_user_session()

        return {"success": True, "message": "User logged out successfully"}

    async def _invalidate_user_session(self):
        await self.user_session_repo.invalidate_user_session(self.user_session)
        await self.user_session_repo.invalidate_user_session_cache(self.user_session)

        if self.request_dto.current_session_id:
            await self.user_session_repo.invalidate_user_session_cache_with_ids(user_id=self.user.id, session_id=self.request_dto.current_session_id)
