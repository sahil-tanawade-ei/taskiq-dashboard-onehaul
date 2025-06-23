from typing import Any

from fastapi import APIRouter, HTTPException
from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_schema import BaseSchema
from app.services.tenants.apis.create_tenant_user import CreateTenantUser, CreateTenantUserRequest
from app.services.tenants.repositories.tenant_repository import TenantRepository
from app.services.tenants.schemas.tenant_schema import TenantCreate
from app.services.tenants.tenant_constants import TENANT_USER_DEFAULT_LOGIN_METHOD

router = APIRouter()


# ======================= Request & Response Schemas =======================

class TenantUserRequestData(BaseSchema):
    name: str
    email: str
    mobile_number: str | None = None
    mobile_country_code: str | None = None
    password: str | None = None
    allowed_login_methods: list[str] = TENANT_USER_DEFAULT_LOGIN_METHOD


class CreateTenantRequest(BaseSchema):
    tenant_name: str
    primary_entity: str
    domain: str = "onehaul.io"
    subdomain: str
    logo_url: str | None = None
    tenant_users: list[TenantUserRequestData]


class TenantUserUserResponseData(BaseSchema):
    id: int
    name: str
    email: str


class CreateTenantResponse(BaseSchema):
    id: int
    tenant_users: list[TenantUserUserResponseData]


# ======================= CreateTenant Handler =======================

class CreateTenant(BaseApiHandler):
    def __init__(self, db_session: AsyncSession, request: CreateTenantRequest):
        self.request = request
        self.db_session = db_session
        self.tenant_repo = TenantRepository(db_session=self.db_session)

    async def execute(self) -> CreateTenantResponse:
        try:
            tenant = await self.__create_tenant()
            tenant_users = await self.__create_tenant_users(tenant_id=tenant.id)
            return self.__generate_response(tenant, tenant_users)

        except Exception as e:
            raise RuntimeError(f"Failed to create tenant: {e}") from e

    async def __create_tenant(self):
        tenant_data = self.request.model_dump(exclude={"tenant_users"})
        tenant_dto = TenantCreate.model_validate(tenant_data)
        tenant = await self.tenant_repo.create_tenant(tenant_dto)
        return tenant

    async def __create_tenant_users(self, tenant_id: int):
        tenant_users = []

        for user in self.request.tenant_users:
            user_dict = user.model_dump(exclude={"allowed_login_methods"})
            tenant_user_request_dict = {"tenant_id": tenant_id, "user": user_dict}

            user_request = CreateTenantUserRequest.model_validate(tenant_user_request_dict)
            tenant_user = await CreateTenantUser(db_session=self.db_session, request=user_request).execute()
            tenant_users.append(tenant_user)

        return tenant_users

    @staticmethod
    def __generate_response(tenant, tenant_users) -> dict[str, Any]:
        return {'id': tenant.id, 'tenant_users': tenant_users}


@router.post("/", response_model=CreateTenantResponse, status_code=201)
async def create_tenant(request: CreateTenantRequest, db_session: AsyncSession = Depends(get_db)):
    try:
        async with db_session.begin():
            handler = CreateTenant(db_session=db_session, request=request)
            result = await handler.execute()

            tenant_users = [
                {
                    "id": user["id"],
                    "name": user["user"]["name"],
                    "email": user["user"]["email"]
                }
                for user in result["tenant_users"]
            ]

            response = CreateTenantResponse.model_validate({
                "id": result["id"],
                "tenant_users": tenant_users
            })

        return response
    except ValueError as e:
        await db_session.rollback()
        raise HTTPException(status_code=400, detail=f"Invalid request data: {e!s}") from e
    except RuntimeError as e:
        await db_session.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create tenant: {e!s}") from e
    except Exception as e:
        await db_session.rollback()
        raise HTTPException(status_code=500, detail=f"Unexpected error: {e!s}") from e
