from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, HTTPException
from fastapi.params import Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.user_session_enums import UserSessionState
from app.core.database import get_db
from app.core.jwt_auth import JwtAuthToken
from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_schema import BaseSchema
from app.services.users.models.user_session import UserSession
from app.services.users.repositories.user_repository import UserRepository

router = APIRouter()


class GetUserSessionRequest(BaseSchema):
    token: str


class GetUserSession(BaseApiHandler):
    def __init__(self, request: GetUserSessionRequest, db_session: AsyncSession):
        self.request = request
        self.db_session = db_session
        self.user_repo = UserRepository(db_session=db_session)

    async def execute(self) -> dict[str, Any]:
        session = await self.__find_session()
        return self.__generate_response(session)

    async def __find_session(self) -> UserSession:
        token_data = JwtAuthToken.decode_access_token(self.request.token)

        if token_data is None:
            raise ValueError("Invalid token")

        session_id = token_data['user_session_id']

        session = await self.user_repo.find_by(UserSession, 'id', value=session_id)

        if session is None:
            raise ValueError("User session not found")
        if session.state != UserSessionState.ACTIVE.value:
            raise ValueError("User session is not active")
        if session.expires_at < datetime.now(timezone.utc):
            raise ValueError("User session has expired")

        return session

    @staticmethod
    def __generate_response(session: UserSession) -> dict[str, Any]:
        return {
            "session_id": session.id,
            "user_id": session.user_id,
            "auth_mode": session.auth_mode,
            "platform": session.platform,
            "expires_at": session.expires_at,
            "mode_access": ['admin-center', 'intelligence', 'logistics']
        }


@router.get("/get_user_session", response_model=dict[str, Any])
async def get_user_session(
        token: str | None = Query(default=None),
        db_session: AsyncSession = Depends(get_db)
):
    try:
        request = GetUserSessionRequest.model_validate({"token": token})
        handler = GetUserSession(request=request, db_session=db_session)
        response = await handler.execute()
        return response
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
