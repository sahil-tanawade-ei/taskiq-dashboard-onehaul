from fastapi import Request

from app.services.users.commands.reset_user_password import ResetUserPassword
from app.services.users.schemas.reset_user_password import (
    ResetUserPasswordRequestDto,
    ResetUserPasswordResponseDto,
)
from app.services.users.user_api_router import UserApiRouter
from app.core.error_handler import AppBusinessLogicError, AppError, AppNotFoundError

router = UserApiRouter()


@router.post("/reset_password", response_model=ResetUserPasswordResponseDto)
async def reset_user_password(request: Request, request_dto: ResetUserPasswordRequestDto):
    db_session = request.state.db_session
    try:
        await ResetUserPassword(request_dto=request_dto, db_session=db_session).execute()

        await db_session.commit()

        return ResetUserPasswordResponseDto(message="Password reset successfully")
    except ValueError as e:
        db_session.rollback()
        raise AppNotFoundError(str(e))
    except RuntimeError as e:
        db_session.rollback()
        raise AppBusinessLogicError(str(e))
    except Exception as e:
        db_session.rollback()
        raise AppError(str(e))
