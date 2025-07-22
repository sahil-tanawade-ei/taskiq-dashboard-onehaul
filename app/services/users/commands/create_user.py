from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppBusinessLogicError, AppError, AppValidationError
from app.extensions.base_command import BaseCommand
from app.services.users.repositories.user_repository import UserRepository
from app.services.users.schemas.create_user import CreateUserRequest
from app.services.users.schemas.user_schema import UserCreate
from app.utils.password_manager import PasswordManager


class CreateUser(BaseCommand):
    def __init__(self, db_session: AsyncSession, request: CreateUserRequest):
        self.request = request
        self.db_session = db_session
        self.password_manager = PasswordManager()
        self.user_repo = UserRepository(db_session=db_session)

    async def execute(self) -> dict[str, Any]:
        try:
            existing_user = await self.user_repo.find_by("email", self.request.email)

            if existing_user is not None:
                raise AppValidationError(details={"email": "Email is already registered"})

            user_data = self.request.model_dump()
            user_data["password"] = self.password_manager.hash_password(self.request.password)

            validated_dto = UserCreate.model_validate(user_data)
            user = await self.user_repo.create_user(payload=validated_dto)

            return self.__generate_response(user)
        except AppError as e:
            raise AppBusinessLogicError(f"Failed to create user: {e}") from e

    @staticmethod
    def __generate_response(user) -> dict[str, Any]:
        return {"id": user.id, "name": user.name, "email": user.email}
