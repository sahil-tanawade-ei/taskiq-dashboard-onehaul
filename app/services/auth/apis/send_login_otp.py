from fastapi import Request

from app.db.transaction import transaction
from app.services.auth.auth_api_router import AuthApiRouter
from app.services.auth.commands.send_login_otp import SendLoginOtp
from app.services.auth.schemas.send_login_otp import SendLoginOtpRequest, SendLoginOtpResponse

router = AuthApiRouter()


@router.post("/send_login_otp", response_model=None)
async def send_app_login_otp(request: Request, request_dto: SendLoginOtpRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        handler_response = await SendLoginOtp(db_session=db_session, request=request_dto).execute()
        response = SendLoginOtpResponse(reference_id=handler_response["id"])
        return response