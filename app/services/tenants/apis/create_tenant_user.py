from typing import Any

from pydantic import Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_schema import BaseSchema
from app.services.tenants.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenants.schemas.tenant_user_schema import TenantUserCreate
from app.services.tenants.tenant_constants import TENANT_USER_DEFAULT_LOGIN_METHOD
from app.services.users.apis.create_user import CreateUser, CreateUserRequest


class TenantUserUserData(BaseSchema):
    name: str
    email: str
    mobile_number: str | None = None
    mobile_country_code: str | None = None
    password: str | None = None


class CreateTenantUserRequest(BaseSchema):
    tenant_id: int
    user: TenantUserUserData
    allowed_login_methods: list[str] = Field(
        default_factory=lambda: [TENANT_USER_DEFAULT_LOGIN_METHOD]
    )


class CreateTenantUserResponse(BaseSchema):
    id: int
    tenant_id: int
    user_id: int


class CreateTenantUser(BaseApiHandler):
    def __init__(self, db_session: AsyncSession, request: CreateTenantUserRequest):
        self.request = request
        self.db_session = db_session
        self.tenant_user_repo = TenantUserRepository(db_session=self.db_session)

    async def execute(self) -> dict[str, Any]:
        try:
            user_data = await self.__create_user()
            tenant_user = await self.__create_tenant_user(user_data)

            return self.__generate_response(tenant_user, user_data)
        except Exception as e:
            raise RuntimeError(f"Failed to create tenant and users: {e}") from e

    async def __create_user(self):
        user_request = CreateUserRequest.model_validate(self.request.user.model_dump())
        user_data = await CreateUser(db_session=self.db_session, request=user_request).execute()
        return user_data

    async def __create_tenant_user(self, user_data):
        tenant_user_payload = self.request.model_dump(exclude={"user"})
        tenant_user_payload['user_id'] = user_data['id']

        tenant_user_dto = TenantUserCreate.model_validate(tenant_user_payload)
        return await self.tenant_user_repo.create_tenant_user(tenant_user_dto)

    @staticmethod
    def __generate_response(tenant_user, user) -> dict[str, Any]:
        return {'id': tenant_user.id, "tenant_id": tenant_user.tenant_id, 'user': user}
