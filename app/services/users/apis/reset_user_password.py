from fastapi import Request

from app.db.transaction import transaction
from app.services.users.commands.reset_user_password import ResetUserPassword
from app.services.users.schemas.reset_user_password import (
    ResetUserPasswordRequestDto,
    ResetUserPasswordResponseDto,
)
from app.services.users.user_api_router import UserApiRouter

router = UserApiRouter()


@router.post("/reset_password", response_model=ResetUserPasswordResponseDto)
async def reset_user_password(request: Request, request_dto: ResetUserPasswordRequestDto):
    db_session = request.state.db_session

    async with transaction(db_session):
        await ResetUserPassword(request_dto=request_dto, db_session=db_session).execute()
        return ResetUserPasswordResponseDto(message="Password reset successfully")
