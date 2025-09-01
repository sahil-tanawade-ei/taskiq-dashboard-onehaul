from starlette.requests import Request

from app.db.transaction import transaction
from app.services.auth.auth_api_router import AuthApiRouter
from app.services.auth.commands.verify_microsoft import VerifyMicrosoft
from app.services.auth.schemas.verify_microsoft import (
    VerifyMicrosoftRequest,
    VerifyMicrosoftResponse,
)
from starlette.requests import Request


# ======= Api Endpoint =======

router = AuthApiRouter()


@router.post("/verify_microsoft", response_model=VerifyMicrosoftResponse)
async def login_with_microsoft(request: Request, request_dto: VerifyMicrosoftRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        return await VerifyMicrosoft(request_dto, db_session, request).execute()
