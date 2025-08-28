from starlette.requests import Request

from app.db.transaction import transaction
from app.services.auth.auth_api_router import AuthApiRouter
from app.services.auth.commands.login_with_password import LoginWithPassword
from app.services.auth.schemas.login_with_password import LoginRequest, LoginResponse


# ======= Api Endpoint =======

router = AuthApiRouter()


@router.post("/login_with_password", response_model=LoginResponse)
async def login(request: Request, request_dto: LoginRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        breakpoint()
        login_handler = LoginWithPassword(request=request_dto, db_session=db_session)
        response = await login_handler.execute()
        return response