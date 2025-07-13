from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import BaseCommand
from app.extensions.base_repository import BaseRepository
from app.services.users.models.user_token import UserToken
from app.services.users.repositories.user_repository import UserRepository
from app.services.users.schemas.reset_user_password import ResetUserPasswordRequestDto
from app.utils.password_manager import PasswordManager
from app.core.error_handler import AppNotFoundError, AppValidationError, AppSerializationError


class ResetUserPassword(BaseCommand):
    def __init__(self, request_dto: ResetUserPasswordRequestDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.user_repo = UserRepository(db_session=db_session)
        self.user_token_repo = BaseRepository(db_session=self.db_session, model=UserToken)
        self.password_manager = PasswordManager()

    async def execute(self) -> None:
        user_token = await self.__find_user_token()

        user = await self.__find_user(user_id=user_token.user_id)

        hashed_password = self.password_manager.hash_password(self.request_dto.password)

        await self.user_repo.update_user_password(user, hashed_password)

        await self.user_repo.mark_user_token_as_used(user_token)

        return

    async def __find_user_token(self):
        user_token = await self.user_token_repo.find_by(
            'reference_id', self.request_dto.reference_id
        )

        if user_token is None:
            raise AppValidationError("Invalid or expired token")

        if user_token.is_expired():
            raise AppValidationError("Token has expired")

        if user_token.is_used():
            raise AppValidationError("Token has already been used")

        return user_token

    async def __find_user(self, user_id: int):
        user = await self.user_repo.find_by_id(user_id)

        if user is None:
            raise AppNotFoundError("User not found")

        return user