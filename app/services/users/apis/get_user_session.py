from typing import Any

from fastapi import HTTPException
from starlette.requests import Request

from app.services.users.commands.get_user_session import GetUserSession
from app.services.users.schemas.get_user_session import GetUserSessionRequest
from app.services.users.user_api_router import UserApiRouter

router = UserApiRouter()


@router.get("/get_user_session", response_model=dict[str, Any])
async def get_user_session(request: Request):
    db_session = request.state.db_session

    try:
        user_session_id = request.state.session_id
        platform_mode = request.state.platform_mode

        cached_key = f"user_session:{user_session_id}:{platform_mode}"

        request = GetUserSessionRequest.model_validate(
            {"session_id": session.id, "platform_mode": request.state.platform_mode}
        )
        handler = GetUserSession(payload=request, db_session=db_session)
        response = await handler.execute()
        return response
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
