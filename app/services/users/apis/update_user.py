from fastapi import APIRouter
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.testing import exclude

from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_schema import BaseSchema
from app.services.users.repositories.user_repository import UserRepository
from app.utils.password_manager import PasswordManager


# ========== Request and Response DTOs =========

class UpdateUserRequestDto(BaseSchema):
    id: int
    name: str | None = None
    email: str | None = None
    password: str | None = None
    primary_mobile_number: str | None = None
    primary_mobile_country_code: str | None = None


class UpdateUserResponseDto(BaseSchema):
    success: bool
    message: str
    id: int


# ========== Logic Layer=========


class UpdateUser(BaseApiHandler):
    def __init__(self, request_dto: UpdateUserRequestDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.user_repo = UserRepository(db_session=db_session)
        self.password_manager = PasswordManager()

    async def execute(self):
        user = await self.user_repo.find_by_id(self.request_dto.id)

        fields_to_update = self.request_dto.model_dump(exclude_none=True, exclude={"id", "password"})

        user = await self.user_repo.update(user, **fields_to_update)

        if self.request_dto.password:
            hashed_password = self.password_manager.hash_password(self.request_dto.password)
        else:
            hashed_password = user.hashed_password

        user = await self.user_repo.update_user_password(user=user, password=hashed_password)

        return {
            "id": user.id,
            "success": True,
            "message": "User updated successfully"
        }
