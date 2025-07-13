from fastapi import Request

from app.services.auth.auth_api_router import AuthApiRouter
from app.services.auth.commands.send_login_otp import SendLoginOtp
from app.services.auth.schemas.send_login_otp import SendLoginOtpRequest, SendLoginOtpResponse
from app.core.error_handler import AppValidationError, AppBusinessLogicError, AppError

router = AuthApiRouter()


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
        raise AppValidationError(str(e)) from e
    except RuntimeError as e:
        await db_session.rollback()
        raise AppBusinessLogicError(str(e)) from e
    except Exception as e:
        await db_session.rollback()
        raise AppError(f"An unexpected error occurred: {e!s}") from e
