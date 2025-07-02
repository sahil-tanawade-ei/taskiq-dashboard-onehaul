import json

from fastapi import APIRouter, HTTPException
from pydantic import UUID4
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_repository import BaseRepository
from app.extensions.base_schema import BaseSchema
from app.services.users.models.user import User
from app.services.users.models.user_token import UserToken
from app.services.users.repositories.user_repository import UserRepository
from app.utils.aes_encryption import AESEncryption
from app.utils.password_manager import PasswordManager


# ============== Reset User Password Dtos ==================================#

class ResetUserPasswordRequestDto(BaseSchema):
    reference_id: UUID4
    password: str


class ResetUserPasswordResponseDto(BaseSchema):
    message: str


# ============== Reset User Password Service ==================================#

class ResetUserPassword(BaseApiHandler):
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
            raise ValueError("Invalid or expired token")

        if user_token.is_expired():
            raise ValueError("Token has expired")

        if user_token.is_used():
            raise ValueError("Token has already been used")

        return user_token

    async def __find_user(self, user_id: int = None):
        user = await self.user_repo.find_by_id(user_id)

        if user is None:
            raise ValueError("User not found")

        return user


# ============== API Router for Reset User Password ==================================#

router = APIRouter()


@router.post("/reset_password", response_model=ResetUserPasswordResponseDto)
async def reset_user_password(request: Request, request_dto: ResetUserPasswordRequestDto):
    db_session = request.state.db_session
    try:
        await ResetUserPassword(request_dto=request_dto, db_session=db_session).execute()

        await db_session.commit()

        return ResetUserPasswordResponseDto(message="Password reset successfully")
    except ValueError as e:
        db_session.rollback()
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        db_session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        db_session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
