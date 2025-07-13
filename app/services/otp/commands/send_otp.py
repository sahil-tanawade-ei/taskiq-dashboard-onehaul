from typing import Any

from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.error_handler import AppValidationError
from app.extensions.base_command import BaseCommand
from app.services.otp.models.otp import Otp
from app.services.otp.repositories.otp_repository import OtpRepositories
from app.services.otp.schemas.otp_schema import GetLatestOtp, OtpCreate
from app.services.otp.schemas.send_otp import SendOtpRequest


class SendOtp(BaseCommand):
    def __init__(self, request: SendOtpRequest, db_session: AsyncSession):
        self.request = request
        self.db_session = db_session
        self.otp_repo = OtpRepositories(db_session=db_session)

    async def execute(self) -> dict[str, Any]:
        existing_otp = await self.__find_exiting_otp()

        otp = existing_otp

        if existing_otp is None:
            otp_data = OtpCreate.model_validate(self.request.model_dump())

            otp = await self.otp_repo.create_otp(otp_data)

        if otp is None:
            raise AppValidationError("Failed to retrieve or create OTP")

        # Currently, the OTP code is not sent via any channel.
        return {"id": otp.reference_id}

    async def __find_exiting_otp(self) -> Otp | None:
        existing_otp = await self.otp_repo.get_latest_otp(GetLatestOtp.model_validate(self.request.model_dump()))
        return existing_otp
