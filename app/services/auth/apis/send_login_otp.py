from typing import Any
from fastapi import Request

from fastapi import APIRouter, Depends, HTTPException
from pydantic import UUID4, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.global_enums import Platform
from app.constants.enums.otp_enums import ContactType, Purpose
from app.core.database import get_db
from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_repository import BaseRepository
from app.extensions.base_schema import BaseSchema
from app.services.otp.apis.send_otp import SendOtp, SendOtpRequest
from app.services.tenant.repositories.tenant_repository import TenantRepository
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.users.repositories.user_repository import UserRepository

router = APIRouter()


# =============================== Request and Response Schemas ===============================
class SendLoginOtpRequest(BaseSchema):
    email: EmailStr
    platform: Platform = Platform.TENANT


class SendLoginOtpResponse(BaseSchema):
    reference_id: UUID4


# ============================== Service Logic ===============================

class SendLoginOtp(BaseApiHandler):
    def __init__(self, db_session: AsyncSession, request: SendLoginOtpRequest):
        self.request = request
        self.db_session = db_session
        self.tenant_repo = TenantRepository(db_session=db_session)
        self.tenant_user_repo = TenantUserRepository(db_session=db_session)
        self.user_repo = UserRepository(db_session=db_session)

    async def execute(self) -> dict[str, Any]:
        await self.__validate_platform()

        user = await self.user_repo.find_by('email', str(self.request.email))

        if user is None:
            raise ValueError(f"User with email {self.request.email} does not exist.")

        tenant_user = await self.tenant_user_repo.find_by('user_id', user.id)

        if tenant_user is None:
            raise ValueError(f"Tenant user for email {self.request.email} does not exist.")

        send_otp_data = {
            "contact_type": ContactType.EMAIL,
            "contact_value": str(self.request.email),
            "purpose": Purpose.LOGIN,
            "platform": Platform.TENANT
        }

        response = await SendOtp(
            db_session=self.db_session, request=SendOtpRequest.model_validate(send_otp_data)
        ).execute()
        return response

    async def __validate_platform(self):
        if self.request.platform != Platform.TENANT:
            raise ValueError(
                f"Invalid platform: {self.request.platform.value}. Only Tenant Admin platform is supported.")


# ============================== API Endpoint ===============================


@router.post("/send_login_otp", response_model=None)
async def send_app_login_otp(request: Request, request_dto: SendLoginOtpRequest):
    db_session = request.state.db_session

    try:
        handler_response = await SendLoginOtp(db_session=db_session, request=request_dto).execute()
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
