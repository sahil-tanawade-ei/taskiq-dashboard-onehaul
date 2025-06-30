import hashlib
import json

from fastapi import APIRouter, HTTPException
from pydantic import UUID4
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_schema import BaseSchema
from app.services.users.models.user import User
from app.services.users.repositories.user_repository import UserRepository


# ========== DTOs ==========

class SendResetPasswordLinkRequestDto(BaseSchema):
    email: str


class ResetPasswordLinkResponseDto(BaseSchema):
    message: str
    reference_id: UUID4  # = todo - Remove this field once the email flow is implemented


# ========== Service ==========

class SendResetPasswordLink(BaseApiHandler):
    def __init__(self, request_dto: SendResetPasswordLinkRequestDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.user_repo = UserRepository(db_session=db_session)

    async def execute(self):
        user = await self.__find_user()
        # validate if user belongs to the tenant or not

        # handle logic for already existing reset password token
        user_token = await self.user_repo.create_reset_password_user_token(user)

        # send email with reset password link - Using above token

        return ResetPasswordLinkResponseDto(
            message="Reset password link sent successfully", reference_id=user_token.reference_id
        )

    async def __find_user(self):
        user = await self.user_repo.find_by(User, 'email', value=self.request_dto.email)

        if user is None:
            raise ValueError("User not found")

        return user


# ========== API Handler  ==========

router = APIRouter()


@router.post("/send_reset_password_link", response_model=ResetPasswordLinkResponseDto)
async def send_reset_password_link(request: Request, request_dto: SendResetPasswordLinkRequestDto):
    db_session = request.state.db_session

    try:
        handler = SendResetPasswordLink(request_dto, db_session)
        response = await handler.execute()
        await db_session.commit()
        return response
    except ValueError as e:
        await db_session.rollback()
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        await db_session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        await db_session.rollback()
        raise HTTPException(status_code=500, detail="Internal Server Error")
