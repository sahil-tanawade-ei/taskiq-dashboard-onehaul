from fastapi import Request

from app.services.users.commands.list_user_session_details import ListUserSessionDetails
from app.services.users.schemas.list_user_session_details import (
    ListUserSessionDetailsRequest,
    ListUserSessionDetailsResponse,
)
from app.services.users.user_api_router import UserApiRouter

router = UserApiRouter()

@router.post(
    "/list_user_session_details",
    response_model=ListUserSessionDetailsResponse
)
async def list_user_session_details(request: Request, request_dto: ListUserSessionDetailsRequest):
    db_session = request.state.db_session
    request_dto.current_session_id = request.state.session_id
    request_dto.filters.user_id = request.state.user_id

    return await ListUserSessionDetails(request_dto=request_dto, db_session=db_session).run()