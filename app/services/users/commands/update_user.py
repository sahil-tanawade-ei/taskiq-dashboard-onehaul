from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import BaseCommand
from app.services.users.repositories.user_repository import UserRepository
from app.services.users.schemas.update_user import UpdateUserRequestDto
from app.utils.password_manager import PasswordManager


class UpdateUser(BaseCommand):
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
