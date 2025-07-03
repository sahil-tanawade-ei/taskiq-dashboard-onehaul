from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_schema import BaseSchema
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.users.models.user import User
from app.services.users.repositories.user_repository import UserRepository

router = APIRouter()


class ValidateUserRequest(BaseSchema):
    email: str | None = None


class ValidateUserResponse(BaseSchema):
    id: int
    name: str
    email: str
    allowed_login_methods: list[str]


class GetUser(BaseApiHandler):
    def __init__(self, request: ValidateUserRequest, db_session: AsyncSession):
        self.request = request
        self.db_session = db_session
        self.user_repo = UserRepository(db_session=db_session)
        self.tenant_user_repo = TenantUserRepository(db_session=db_session)

    async def execute(self) -> dict[str, Any]:
        if self.request.email is not None:
            user = await self.user_repo.find_by('email', self.request.email)
        else:
            raise ValueError("email must be provided")

        if not user:
            raise ValueError("User not found")

        tenant_user = await self.tenant_user_repo.find_by('user_id', user.id)

        if not tenant_user:
            raise ValueError("Tenant user not found for the given user")

        allowed_login_methods = tenant_user.allowed_login_methods

        return {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "allowed_login_methods": allowed_login_methods
        }


@router.get("/validate_user", response_model=ValidateUserResponse)
async def validate_user(request: Request, email: str = Query()):
    try:
        db_session = request.state.db_session
        request = ValidateUserRequest.model_validate({"email": email})
        handler = GetUser(request=request, db_session=db_session)
        return await handler.execute()
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {str(e)}")
