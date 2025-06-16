from http import HTTPStatus

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.users.commands.base_user_command import BaseUserCommand
from app.services.users.models.user import User
from app.services.users.repositories.user_writers import UserWriters
from app.services.users.schemas.user_schema import UserCreate
from app.utils.password_manager import PasswordManager

logger = logging.getLogger(__name__)


class CreateUser(BaseUserCommand):

    def __init__(self, session: AsyncSession):
        super().__init__(session)
        self.user_writer = UserWriters(db_session=self.session)
        self.password_manager = PasswordManager()

    async def execute(self, user_input: UserCreate) -> User:
        try:
            self._validate_user_input(user_input=user_input)
            user_data = user_input.model_dump(exclude={"password"})
            hash_password = self.password_manager.hash_password(user_input.password)
            user_input = UserCreate.model_validate({**user_data, 'password': hash_password})

            result = await self.user_writer.add_user(user_input=user_input)

            logger.info(f"User created successfully with email: {user_input.email}")

            return result

        except IntegrityError as e:
            logger.warning(f"User creation failed - duplicate email: {user_input.email}")
            raise HTTPException(
                status_code=HTTPStatus.CONFLICT,
                detail="User with this email already exists"
            ) from e

        except ValueError as e:
            logger.warning(f"User creation failed - validation error: {str(e)}")
            raise HTTPException(
                status_code=HTTPStatus.BAD_REQUEST,
                detail=str(e)
            ) from e

        except Exception as e:
            logger.error(f"Unexpected error during user creation: {str(e)}")
            raise HTTPException(
                status_code=HTTPStatus.INTERNAL_SERVER_ERROR,
                detail="Internal server error occurred"
            ) from e

    def _validate_user_input(self, user_input: UserCreate) -> None:
        if not user_input.email:
            raise ValueError("Email is required and cannot be empty")
