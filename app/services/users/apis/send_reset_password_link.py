from starlette.requests import Request

from app.core.error_handler import AppNotFoundError, AppBusinessLogicError, AppError, AppValidationError
from app.services.users.commands.send_reset_password_link import SendResetPasswordLink
from app.services.users.schemas.send_reset_password_link import (
    ResetPasswordLinkResponseDto,
    SendResetPasswordLinkRequestDto,
)
from app.services.users.user_api_router import UserApiRouter

router = UserApiRouter()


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
        raise AppNotFoundError(str(e))
    except RuntimeError as e:
        await db_session.rollback()
        raise AppBusinessLogicError(str(e))
    except Exception:
        await db_session.rollback()
        raise AppError("Internal Server Error")
