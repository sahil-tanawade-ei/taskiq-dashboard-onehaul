from fastapi import Request

from app.services.auth.auth_api_router import AuthApiRouter
from app.services.auth.commands.verify_login_otp import VerifyLoginOtp
from app.services.auth.schemas.verify_login_otp import VerifyLoginOtpRequest, VerifyLoginOtpResponse
from app.core.error_handler import AppValidationError, AppBusinessLogicError, AppError

# ============================== API Endpoint ===============================

router = AuthApiRouter()


@router.post("/verify_login_otp", response_model=VerifyLoginOtpResponse)
async def verify_login_otp(request: Request, payload: VerifyLoginOtpRequest) -> VerifyLoginOtpResponse:
    db_session = request.state.db_session

    try:
        handler = VerifyLoginOtp(request_dto=payload, db_session=db_session, request=request)
        response_data = await handler.execute()
        response = VerifyLoginOtpResponse.model_validate(response_data)
        await db_session.commit()
        return response
    except ValueError as e:
        await db_session.rollback()
        raise AppValidationError(str(e)) from e
    except RuntimeError as e:
        await db_session.rollback()
        raise AppBusinessLogicError(f"Internal server error: {e!s}") from e
    except Exception as e:
        await db_session.rollback()
        raise AppError(f"Failed to verify login OTP: {e!s}") from e
