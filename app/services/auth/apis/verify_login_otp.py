from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import UUID4
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.constants.enums.user_session_enums import UserSessionAuthMode
from app.core.database import get_db
from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_schema import BaseSchema
from app.services.auth.apis.generate_auth_token import GenerateAuthToken, GenerateAuthTokenRequest
from app.services.otp.models.otp import Otp
from app.services.otp.repositories.otp_repository import OtpRepositories
from app.services.users.apis.create_user_session import CreateUserSession, CreateUserSessionRequest
from app.services.users.models.user import User
from app.services.users.repositories.user_repository import UserRepository

router = APIRouter()


class VerifyLoginOtpRequest(BaseSchema):
    otp_code: str
    reference_id: UUID4


class VerifyLoginOtpResponse(BaseSchema):
    success: bool
    access_token: str
    user_id: int


class VerifyLoginOtp(BaseApiHandler):
    def __init__(self, request: VerifyLoginOtpRequest, db_session: AsyncSession):
        self.request = request
        self.db_session = db_session
        self.otp_repo = OtpRepositories(db_session=db_session)
        self.user_repo = UserRepository(db_session=db_session)

    async def execute(self, request_headers: dict | None = None) -> dict[str, Any]:
        otp = await self.otp_repo.find_by('reference_id', self.request.reference_id)

        self.__validate_otp(otp)
        await self.otp_repo.mark_otp_used(otp)

        user = await self.user_repo.find_by("email", otp.contact_value)

        if not user:
            raise ValueError(f"User not found with email: {otp.contact_value}")

        session_data = await self.__create_user_session(otp, user, request_headers)

        token_data = await self.__generate_token(session_data, user, otp)

        return {
            "success": True,
            "access_token": token_data["token"],
            "user_id": user.id
        }

    def __validate_otp(self, otp: Otp) -> None:
        if not otp:
            raise ValueError("OTP not found")

        if otp.otp_code != self.request.otp_code:
            raise ValueError("Invalid OTP code")

        if otp.is_expired():
            raise ValueError("OTP has expired")

        if otp.is_used:
            raise ValueError("OTP has already been used")

    async def __create_user_session(self, otp: Otp, user: User, request_headers: dict | None = None) -> dict[str, Any]:
        user_ip = request_headers.get('X-Forwarded-For', 'unknown') if request_headers else 'unknown'
        user_agent = request_headers.get('User-Agent', 'unknown') if request_headers else {'key': 'unknown'}

        request_data = {
            "user_id": user.id,
            "auth_mode": UserSessionAuthMode.OTP,
            "platform": otp.platform,
            "user_ip": user_ip,
            "user_agent": user_agent
        }

        request_dto = CreateUserSessionRequest.model_validate(request_data)
        session_handler = CreateUserSession(request_dto=request_dto, db_session=self.db_session)
        return await session_handler.execute()

    async def __generate_token(self, session: dict[str, Any], user: User, otp: Otp) -> dict[str, Any]:
        request_data = {
            "user_id": user.id,
            "user_session_id": session['session_id'],
            "platform": otp.platform
        }

        request_dto = GenerateAuthTokenRequest.model_validate(request_data)
        token_handler = GenerateAuthToken(request=request_dto, db_session=self.db_session)
        return token_handler.execute()


@router.post("/verify_login_otp", response_model=VerifyLoginOtpResponse)
async def verify_login_otp(request: Request, payload: VerifyLoginOtpRequest) -> VerifyLoginOtpResponse:
    db_session = request.state.db_session

    try:
        handler = VerifyLoginOtp(request=payload, db_session=db_session)
        response_data = await handler.execute()
        response = VerifyLoginOtpResponse.model_validate(response_data)
        await db_session.commit()
        return response
    except ValueError as e:
        await db_session.rollback()
        raise HTTPException(status_code=400, detail=str(e)) from e
    except RuntimeError as e:
        await db_session.rollback()
        raise HTTPException(status_code=500, detail=f"Internal server error: {e!s}") from e
    except Exception as e:
        await db_session.rollback()
        raise RuntimeError(f"Failed to verify login OTP: {e!s}") from e
