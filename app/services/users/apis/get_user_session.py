from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, HTTPException
from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.user_session_enums import UserSessionState
from app.core.database import get_db
from app.core.jwt_auth import JwtAuthToken
from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_schema import BaseSchema
from app.services.tenants.repositories.tenant_repository import TenantRepository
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
        self.tenant_repo = TenantRepository(db_session=self.db_session)

    async def execute(self) -> dict[str, Any]:
        session = await self.__find_session()
        all_tenants = await self._find_all_tenants(session)
        return self.__generate_response(session, all_tenants)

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

    async def _find_all_tenants(self, session: UserSession) -> list[dict[str, Any]]:
        tenants = await self.tenant_repo.get_all_tenants_by_user(session.user_id)

        if not tenants:
            raise ValueError("No tenants found for the user")

        all_tenants = []

        for tenant in tenants:
            tenant_user = tenant.get('tenant_user')

            all_tenants.append({
                "id": tenant.get('id'),
                "tenant_name": tenant.get('tenant_name'),
                "state": tenant.get('state'),
                "subdomain": tenant.get('subdomain'),
                "website_url": tenant.get('website_url'),
                "allowed_login_methods": tenant_user.get("allowed_login_methods"),

            })

        return all_tenants

    @staticmethod
    def __generate_response(session: UserSession, all_tenants) -> dict[str, Any]:
        return {
            "session_id": session.id,
            "user_id": session.user_id,
            "auth_mode": session.auth_mode,
            "platform": session.platform,
            "expires_at": session.expires_at,
            "tenants": all_tenants
        }


@router.post("/get_user_session", response_model=dict[str, Any])
async def get_user_session(request: GetUserSessionRequest, db_session: AsyncSession = Depends(get_db)):
    try:
        handler = GetUserSession(request=request, db_session=db_session)
        response = await handler.execute()
        return response
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
