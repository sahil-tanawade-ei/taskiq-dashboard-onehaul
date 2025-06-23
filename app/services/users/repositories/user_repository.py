from sqlalchemy.exc import SQLAlchemyError

from app.extensions.base_repository import BaseRepository
from app.services.users.models.user import User
from app.services.users.models.user_session import UserSession
from app.services.users.schemas.user_schema import UserCreate, UserSessionCreate


class UserRepository(BaseRepository):
    async def create_user(self, payload: UserCreate) -> User:
        user_data = payload.model_dump(exclude={"password"})
        user_data["hashed_password"] = payload.password
        user = User(**user_data)
        try:
            self.db_session.add(user)
            await self.db_session.flush()
            return user

        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error occurred while creating user: {e!s}") from e

        except Exception as e:
            raise RuntimeError(f"Unexpected error during user creation: {e!s}") from e

    async def create_user_session(self, user: User, dto: UserSessionCreate) -> UserSession:
        try:
            session_payload = dto.model_dump(exclude={"auth_mode", "platform"})
            session_payload["auth_mode"] = dto.auth_mode.value
            session_payload["platform"] = dto.platform.value
            session_payload['user'] = user

            user_session = UserSession(**session_payload)
            self.db_session.add(user_session)
            await self.db_session.flush()
            return user_session

        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error occurred while creating user session: {e!s}") from e

        except Exception as e:
            raise RuntimeError(f"Unexpected error during user session creation: {e!s}") from e
