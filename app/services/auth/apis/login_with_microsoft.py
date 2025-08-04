from starlette.requests import Request

from app.services.auth.auth_api_router import AuthApiRouter
from app.services.auth.commands.login_with_microsoft import LoginWithMicrosoft
from app.services.auth.schemas.login_with_microsoft import (
    LoginWithMicrosoftRequest,
    LoginWithMicrosoftResponse,
)

# ======= Api Endpoint =======

router = AuthApiRouter()


@router.post("/login_with_microsoft", response_model=LoginWithMicrosoftResponse)
async def login_with_microsoft(request: Request, request_dto: LoginWithMicrosoftRequest):
    db_session = request.state.db_session
    return await LoginWithMicrosoft(db_session, request_dto).execute()
