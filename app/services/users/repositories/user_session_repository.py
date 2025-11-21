from datetime import datetime, timezone
from collections.abc import Sequence
from typing import Any

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.constants.enums.user_session_enums import UserSessionState
from app.core.error_handler import AppDatabaseError
from app.core.redis_cache import redis_cache
from app.extensions.base_repository import BaseRepository
from app.services.users.models.user import User
from app.services.users.models.user_session import UserSession
from app.services.users.models.user_session_mapping import UserSessionMapping
from app.services.users.schemas.user_schema import UserSessionCreate


class UserSessionRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=UserSession)
        self.db_session = db_session

    async def create_user_session(self, user: User, dto: UserSessionCreate) -> UserSession:
        try:
            session_payload = dto.to_dict()
            session_payload['user'] = user

            user_session = UserSession(**session_payload)
            self.db_session.add(user_session)
            await self.db_session.flush()
            return user_session

        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while creating user session: {e!s}") from e

        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during user session creation: {e!s}") from e

    async def invalidate_user_session(self, user_session: UserSession) -> None:
        try:
            user_session.state = UserSessionState.INACTIVE.value
            self.db_session.add(user_session)
            await self.db_session.flush()

        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while invalidating user session: {e!s}") from e

        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during user session invalidation: {e!s}") from e

    async def fetch_expired_sessions(self) -> Sequence[UserSession]:
        query = await self.db_session.execute(
            select(UserSession).where(
                UserSession.state == UserSessionState.ACTIVE.value,
                UserSession.expires_at < datetime.now(timezone.utc),
            )
        )

        return query.scalars().all()

    @staticmethod
    async def invalidate_user_session_cache(user_session: UserSession) -> None:
        try:
            cached_key_prefix = f"user:{user_session.user_id}:user_session:{user_session.id}:"
            await redis_cache.flush_by_prefix(cached_key_prefix)

        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during user session cache invalidation: {e!s}") from e

    async def create_user_session_mapping(self, user_session: UserSession,
                                          payload: dict[str, Any]) -> UserSessionMapping:
        try:
            create_params = {
                "user_session": user_session,
                "platform_mode": payload.get("platform_mode"),
                "tenant_entity_id": payload.get("tenant_entity_id")
            }

            session_mapping = UserSessionMapping(**create_params)

            self.db_session.add(session_mapping)
            await self.db_session.flush()
            return session_mapping

        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while creating user session mapping: {e!s}") from e

        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during user session mapping creation: {e!s}") from e

    async def find_active_user_session_by_user(self, user: User, user_session_id: int) -> UserSession | None:
        try:
            query = await self.db_session.execute(
                select(UserSession).where(
                    UserSession.user_id == user.id,
                    UserSession.id == user_session_id,
                    UserSession.state == UserSessionState.ACTIVE.value,
                )
            )

            return query.scalar_one_or_none()

        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while finding user session: {e!s}") from e

        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during user session retrieval: {e!s}") from e

    async def find_user_session_with_mapping(self, user_session_id: int) -> UserSession | None:
        try:
            query = await self.db_session.execute(
                select(UserSession).where(
                    UserSession.id == user_session_id,
                    UserSession.state == UserSessionState.ACTIVE.value,
                ).options(selectinload(UserSession.user_session_mappings))
            )

            return query.scalar_one_or_none()

        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while finding user session with mapping: {e!s}") from e

        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during user session with mapping retrieval: {e!s}") from e

    async def find_active_sessions_by_user(self, user: User) -> Sequence[UserSession]:
        try:
            query = await self.db_session.execute(
                select(UserSession).where(
                    UserSession.user_id == user.id,
                    UserSession.state == UserSessionState.ACTIVE.value,
                )
            )

            return query.scalars().all()

        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while finding active sessions by user: {e!s}") from e

        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during active sessions retrieval: {e!s}") from e

    async def verify_totp_user_session(self, user_session_id: int) -> UserSession:
        try:
            query = await self.db_session.execute(
                select(UserSession).where(
                    UserSession.id == user_session_id,
                    UserSession.state == UserSessionState.ACTIVE.value,
                )
            )

            user_session = query.scalar_one_or_none()

            if not user_session:
                raise AppDatabaseError(f"Active user session with id {user_session_id} not found")

            user_session.is_totp_verified = True
            self.db_session.add(user_session)
            await self.db_session.flush()

            await self.invalidate_user_session_cache(user_session)
            return user_session

        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while verifying TOTP for user session: {e!s}") from e

        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during TOTP verification: {e!s}") from e

    async def get_user_active_session_counts(self, user_id: int) -> int:
        records = await self.find_multiples({"user_id": user_id, "state": UserSessionState.ACTIVE.value})

        return len(records)

    async def invalidate_user_session_cache_with_ids(self, user_id: int, session_id: int) -> None:
        try:
            cached_key_prefix = f"user:{user_id}:user_session:{session_id}:"
            await redis_cache.flush_by_prefix(cached_key_prefix)

        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during user session cache invalidation: {e!s}") from e
