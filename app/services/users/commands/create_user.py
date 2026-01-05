from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppValidationError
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
        existing_user = await self.user_repo.find_by("email", self.request.email)

        if existing_user is not None:
            raise AppValidationError(details={"email": "Email is already registered"})

        user_data = self.request.to_dict()
        user_data["password"] = self.password_manager.hash_password(self.request.password)

        validated_dto = UserCreate.model_validate(user_data)
        user = await self.user_repo.create_user(payload=validated_dto)

        return {
            "id": user.id, 
            "name": user.name, 
            "alternate_email": user.alternate_email,
            "email": user.email, 
            "primary_mobile_country_code": user.primary_mobile_country_code,
            "primary_mobile_number": user.primary_mobile_number,
            "alternate_mobile_country_code": user.alternate_mobile_country_code,
            "alternate_mobile_number": user.alternate_mobile_number,
            "reference_id": user.reference_id
        }
