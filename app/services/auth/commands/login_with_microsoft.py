from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import BaseCommand
from app.services.auth.schemas.login_with_microsoft import LoginWithMicrosoftRequest
from app.utils.microsoft_helper import MicrosoftHelper

microsoft = MicrosoftHelper()

class LoginWithMicrosoft(BaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: LoginWithMicrosoftRequest):
        self.request_dto = request_dto
        self.db_session = db_session

    async def execute(self) -> dict[str, Any]:
        redirect_url = microsoft.get_microsoft_login_url(email = self.request_dto.email)

        return {
            'redirect_url': redirect_url
        }
