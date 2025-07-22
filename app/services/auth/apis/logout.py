from starlette.requests import Request

from app.db.transaction import transaction
from app.services.auth.commands.logout import LogoutCommand
from app.services.auth.schemas.logout import LogoutRequest, LogoutResponse
from app.services.users.user_api_router import UserApiRouter

router = UserApiRouter()


@router.post("/logout", response_model=LogoutResponse)
async def logout(request: Request) -> LogoutResponse:
    db_session = request.state.db_session

    async with transaction(db_session):
        user = request.state.current_user
        dto_payload = {"user_id": user['id'], "user_session_id": request.state.session_id}
        command_dto = LogoutRequest.model_validate(dto_payload)
        command = LogoutCommand(request_dto=command_dto, db_session=db_session)
        result = await command.execute()
        return LogoutResponse.model_validate(result)
