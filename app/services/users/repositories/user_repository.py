from datetime import datetime, timedelta, timezone

from sqlalchemy import Select, func, or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.user_enums import ResetPasswordTokenExpiration
from app.constants.enums.user_token_enums import UserTokenState
from app.extensions.base_repository import BaseRepository
from app.services.users.models.user import User
from app.services.users.models.user_session import UserSession
from app.services.users.models.user_token import UserToken
from app.services.users.schemas.user_schema import UserCreate, UserSessionCreate, UserUpdate


class UserRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=User)
        self.db_session = db_session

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

    async def update_user_password(self, user: User, password: str) -> User:
        try:
            user.hashed_password = password
            self.db_session.add(user)
            return user

        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error occurred while updating user password: {e!s}") from e

        except Exception as e:
            raise RuntimeError(f"Unexpected error during user password update: {e!s}") from e

    async def create_reset_password_user_token(self, user: User) -> UserToken:
        try:
            user_token_create = {
                "token_type": "reset_password",
                "user_id": user.id,
                "expires_at": datetime.now(timezone.utc) + timedelta(minutes=ResetPasswordTokenExpiration.SHORT.value),
                "state": UserTokenState.ACTIVE.value
            }

            user_token = UserToken(**user_token_create)

            self.db_session.add(user_token)
            await self.db_session.flush()
            return user_token

        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error occurred while creating user token: {e!s}") from e

        except Exception as e:
            raise RuntimeError(f"Unexpected error during user token creation: {e!s}") from e

    async def mark_user_token_as_used(self, user_token: UserToken) -> UserToken:
        try:
            user_token.state = UserTokenState.USED.value
            self.db_session.add(user_token)
            await self.db_session.flush()
            return user_token

        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error occurred while marking user token as used: {e!s}") from e

        except Exception as e:
            raise RuntimeError(f"Unexpected error during user token update: {e!s}") from e

    async def update_user(self, user: User, payload: UserUpdate) -> User:
        try:
            user_data = payload.model_dump(exclude={"password"})
            for key, value in user_data.items():
                setattr(user, key, value) if value else None

            self.db_session.add(user)
            await self.db_session.flush()
            return user

        except SQLAlchemyError as e:
            raise RuntimeError(f"Database error occurred while updating user: {e!s}") from e

        except Exception as e:
            raise RuntimeError(f"Unexpected error during user update: {e!s}") from e

    @staticmethod
    def apply_email_filter(query: Select, email: str) -> Select:
        return query.where(User.email.ilike(f"%{email}%"))

    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        return query.where(
            or_(
                User.name.ilike(f"%{search_query}%"),
                User.email.ilike(f"%{search_query}%"),
                func.concat(User.primary_mobile_country_code, User.primary_mobile_number).ilike(f"%{search_query}%")
            )
        )
