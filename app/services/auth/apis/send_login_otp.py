from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import UUID4, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.global_enums import Platform
from app.constants.enums.otp_enums import ContactType, Purpose
from app.core.database import get_db
from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_schema import BaseSchema
from app.services.otp.apis.send_otp import SendOtp, SendOtpRequest
from app.services.tenants.repositories.tenant_user_repository import TenantUserRepository

router = APIRouter()


# =============================== Request and Response Schemas ===============================
class SendLoginOtpRequest(BaseSchema):
    email: EmailStr
    platform: Platform = Platform.APP


class SendLoginOtpResponse(BaseSchema):
    reference_id: UUID4


# ============================== Service Logic ===============================

class SendLoginOtp(BaseApiHandler):
    def __init__(self, db_session: AsyncSession, request: SendLoginOtpRequest):
        self.request = request
        self.db_session = db_session
        self.tenant_user_repo = TenantUserRepository(db_session=db_session)

    async def execute(self) -> dict[str, Any]:
        await self.__validate_platform()
        await self.__validate_email()

        send_otp_data = {
            "contact_type": ContactType.EMAIL,
            "contact_value": str(self.request.email),
            "purpose": Purpose.LOGIN,
            "platform": Platform.APP
        }

        response = await SendOtp(
            db_session=self.db_session, request=SendOtpRequest.model_validate(send_otp_data)
        ).execute()
        return response

    async def __validate_email(self):
        tenant_user = await self.tenant_user_repo.get_tenant_user_by_email(email=str(self.request.email))
        if tenant_user is None:
            raise ValueError(f"User with email {self.request.email} does not exist.")

    async def __validate_platform(self):
        if self.request.platform != Platform.APP:
            raise ValueError(f"Invalid platform: {self.request.platform.value}. Only APP platform is supported.")


# ============================== API Endpoint ===============================


@router.post("/send_login_otp", response_model=None)
async def send_app_login_otp(request: SendLoginOtpRequest, db_session: AsyncSession = Depends(get_db)):
    db_session = db_session or get_db()
    try:
        handler_response = await SendLoginOtp(db_session=db_session, request=request).execute()
        response = SendLoginOtpResponse(reference_id=handler_response["id"])
        await db_session.commit()
        return response
    except ValueError as e:
        await db_session.rollback()
        raise HTTPException(status_code=400, detail=str(e)) from e
    except RuntimeError as e:
        await db_session.rollback()
        raise HTTPException(status_code=500, detail=str(e)) from e
    except Exception as e:
        await db_session.rollback()
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {e!s}") from e
