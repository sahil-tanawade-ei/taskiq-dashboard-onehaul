from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import BaseCommand
from app.services.users.repositories.user_repository import UserRepository
from app.services.users.schemas.send_reset_password_link import (
    ResetPasswordLinkResponseDto,
    SendResetPasswordLinkRequestDto,
)
from app.core.error_handler import AppNotFoundError


class SendResetPasswordLink(BaseCommand):
    def __init__(self, request_dto: SendResetPasswordLinkRequestDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.user_repo = UserRepository(db_session=db_session)

    async def execute(self):
        user = await self.__find_user()

        user_token = await self.user_repo.create_reset_password_user_token(user)

        return ResetPasswordLinkResponseDto(
            message="Reset password link sent successfully", reference_id=user_token.reference_id
        )

    async def __find_user(self):
        user = await self.user_repo.find_by('email', value=self.request_dto.email)

        if user is None:
            raise AppNotFoundError("User not found")

        return user