from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.coercions import expect

from app.extensions.base_command import AsyncBaseCommand
from app.services.users.repositories.user_session_repository import UserSessionRepository


class CleanupExpiredSessions(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession) -> None:
        super().__init__(db_session=db_session)
        self.user_session_repository = UserSessionRepository(self.db_session)

    async def execute(self) -> None:
        expired_sessions = await self.user_session_repository.fetch_expired_sessions()

        for session in expired_sessions:
            try:
                await self.user_session_repository.invalidate_user_session(session)
                await self.user_session_repository.invalidate_user_session_cache(session)
            except Exception:
                continue

        await self.db_session.commit()

        return
