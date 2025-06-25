from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_schema import BaseSchema
from app.services.tenant.models.tenant_user import TenantUser
from app.services.users.models.user import User
from app.services.users.repositories.user_repository import UserRepository

router = APIRouter()


class GetUserRequest(BaseSchema):
    user_id: int | None = None
    email: str | None = None


class GetUserResponse(BaseSchema):
    id: int
    name: str
    email: str
    allowed_login_methods: list[str]


class GetUser(BaseApiHandler):
    def __init__(self, request: GetUserRequest, db_session: AsyncSession):
        self.request = request
        self.db_session = db_session
        self.user_repo = UserRepository(db_session=db_session)

    async def execute(self) -> dict[str, Any]:
        if self.request.user_id is not None:
            user = await self.user_repo.find_by_id(User, self.request.user_id)
        elif self.request.email is not None:
            user = await self.user_repo.find_by(User, 'email', self.request.email)
        else:
            raise ValueError("Either user_id or email must be provided")

        if not user:
            raise ValueError("User not found")

        # import ipdb; ipdb.set_trace()
        tenant_user = await self.user_repo.find_by(TenantUser, 'user_id', user.id)

        if not tenant_user:
            raise ValueError("Tenant user not found for the given user")
        allowed_login_methods = tenant_user.allowed_login_methods

        return {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "allowed_login_methods": allowed_login_methods
        }


@router.get("/", response_model=GetUserResponse)
async def get_user(
        user_id: int | None = Query(default=None),
        email: str | None = Query(default=None),
        db_session: AsyncSession = Depends(get_db)
):
    try:
        request = GetUserRequest.model_validate({"user_id": user_id, "email": email})
        handler = GetUser(request=request, db_session=db_session)
        return await handler.execute()
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {str(e)}")
