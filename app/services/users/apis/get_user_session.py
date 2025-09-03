from starlette.requests import Request

from app.services.users.commands.get_user_session import GetUserSession
from app.services.users.schemas.get_user_session import (
    GetUserSessionRequest,
    GetUserSessionResponse,
)
from app.services.users.user_api_router import UserApiRouter

router = UserApiRouter()


@router.get("/get_user_session", response_model=GetUserSessionResponse)
async def get_user_session(fastapi_request: Request):
    db_session = fastapi_request.state.db_session

    try:
        user_session_id = fastapi_request.state.session_id
        request_dto = GetUserSessionRequest.model_validate(
            {
                "session_id": user_session_id,
                "platform_mode": fastapi_request.state.platform_mode,
                "tenant_entity_id": fastapi_request.state.current_tenant_entity_id,
                "user_id": fastapi_request.state.user_id,
            }
        )
        handler = GetUserSession(payload=request_dto, db_session=db_session)
        response = await handler.execute()

        response['tenant'] = fastapi_request.state.current_tenant

        return response
    except Exception:
        raise
