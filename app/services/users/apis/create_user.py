from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import EmailStr
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_schema import BaseSchema
from app.services.users.repositories.user_repository import UserRepository
from app.services.users.schemas.user_schema import UserCreate
# from app.services.users.schemas.user_schema import UserCreate
from app.utils.password_manager import PasswordManager

router = APIRouter()


class CreateUserRequest(BaseSchema):
    name: str
    email: EmailStr
    primary_mobile_number: str
    primary_mobile_country_code: str
    password: str
    oh_user_id: int | None = None


class CreateUserResponse(BaseSchema):
    id: int
    name: str
    email: EmailStr


class CreateUser(BaseApiHandler):
    def __init__(self, db_session: AsyncSession, request: CreateUserRequest):
        self.request = request
        self.db_session = db_session
        self.password_manager = PasswordManager()
        self.user_repo = UserRepository(db_session=db_session)

    async def execute(self) -> dict[str, Any]:
        try:
            user_data = self.request.model_dump()
            user_data["password"] = self.password_manager.hash_password(self.request.password)

            validated_dto = UserCreate.model_validate(user_data)
            user = await self.user_repo.create_user(payload=validated_dto)

            return self.__generate_response(user)
        except Exception as e:
            raise RuntimeError(f"Failed to create user: {e}") from e

    @staticmethod
    def __generate_response(user) -> dict[str, Any]:
        return {"id": user.id, "name": user.name, "email": user.email}
