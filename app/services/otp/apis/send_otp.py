from typing import Any

from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.global_enums import Platform
from app.constants.enums.otp_enums import ContactType, Purpose
from app.core.database import get_db
from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_schema import BaseSchema
from app.services.otp.models.otp import Otp
from app.services.otp.repositories.otp_repositories import OtpRepositories
from app.services.otp.schemas.otp_schema import GetLatestOtp, OtpCreate


class SendOtpRequest(BaseSchema):
    contact_type: ContactType
    contact_value: str
    purpose: Purpose
    platform: Platform = Platform.APP


class SendOtp(BaseApiHandler):
    def __init__(self, request: SendOtpRequest, db_session: AsyncSession = Depends(get_db)):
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
            raise ValueError("Failed to retrieve or create OTP")

        # Currently, the OTP code is not sent via any channel.
        return {"id": otp.reference_id}

    async def __find_exiting_otp(self) -> Otp | None:
        existing_otp = await self.otp_repo.get_latest_otp(GetLatestOtp.model_validate(self.request.model_dump()))
        return existing_otp
