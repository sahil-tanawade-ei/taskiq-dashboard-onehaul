from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.tenant_enums import (
    TenantUserLoginMethods,
    TenantUserOnboardingState
)
from app.core.database import get_db
from app.core.error_handler import AppBusinessLogicError, AppError
from app.extensions.base_schema import BaseSchema
from app.internal.apis.base_internal_api_handler import BaseInternalApiHandler
from app.services.tenant.models.tenant import Tenant
from app.services.tenant.models.tenant_entity import TenantEntity
from app.services.tenant.repositories.tenant_repository import TenantRepository
from app.services.tenant.schemas.tenant_schema import (
    TenantCreate,
    TenantEntityCreate,
    TenantEntityUserCreate,
)
from app.services.tenant.schemas.tenant_user_schema import TenantUserCreate
from app.services.users.commands.create_user import CreateUser
from app.services.users.schemas.create_user import CreateUserRequest

router = APIRouter()


class TenantUserRequestData(BaseSchema):
    name: str
    email: str
    primary_mobile_number: str | None = None
    primary_mobile_country_code: str | None = None
    password: str | None = None
    allowed_login_methods: list[str] = [TenantUserLoginMethods.DEFAULT_LOGIN_METHOD.value]
    oh_user_id: int | None = None


class OnboardTenantRequest(BaseSchema):
    tenant_name: str
    primary_entity: str
    domain: str = "onehaul.io"
    subdomain: str
    logo_url: str | None = None
    oh_tenant_id: int | None = None
    user: TenantUserRequestData


class OnboardTenant(BaseInternalApiHandler):
    def __init__(self, request: OnboardTenantRequest, db_session: AsyncSession):
        self.db_session = db_session
        self.request = request
        self.tenant_repo = TenantRepository(db_session=db_session)

    async def execute(self) -> Tenant:
        tenant_data = self.request.model_dump(exclude={"user", "primary_entity"})

        tenant_dto = TenantCreate.model_validate(tenant_data)

        tenant = await self.tenant_repo.create_tenant(tenant_dto)

        tenant_entity = await self.__create_tenant_entity(tenant)

        user = await self.__create_user()

        await self.__create_tenant_user(tenant=tenant, user=user, tenant_entity=tenant_entity)

        await self.__create_tenant_entity_user(tenant_entity=tenant_entity, user=user)

        return tenant

    async def __create_user(self) -> dict[str, Any]:
        create_user_data = self.request.user.model_dump(exclude={"allowed_login_methods"})
        create_user_request = CreateUserRequest.model_validate(create_user_data)

        response = await CreateUser(db_session=self.db_session, request=create_user_request).execute()
        if not response:
            raise AppBusinessLogicError("Failed to create user during tenant onboarding.")

        return response

    async def __create_tenant_user(self, tenant: Tenant, user: dict[str, Any], tenant_entity: TenantEntity) -> None:
        tenant_user_data = {
            "user_id": user["id"],
            "allowed_login_methods": self.request.user.allowed_login_methods,
            "tenant_id": tenant.id,
            "employment_entity_id": tenant_entity.id,
            "onboarding_state": TenantUserOnboardingState.COMPLETED,
            "allowed_platform_modes": [
                PlatformModes.ADMIN_CENTER,
                PlatformModes.LOGISTICS,
                PlatformModes.ANALYTICS
            ]
        }

        tenant_user_dto = TenantUserCreate.model_validate(tenant_user_data)

        await self.tenant_repo.create_tenant_user(tenant, tenant_user_dto)
        return

    async def __create_tenant_entity(self, tenant: Tenant) -> TenantEntity:
        tenant_entity_data = {
            "legal_name": self.request.primary_entity,
            "short_name": self.request.primary_entity,
            "is_primary": True,
        }

        tenant_entity_dto = TenantEntityCreate.model_validate(tenant_entity_data)

        tenant_entity = await self.tenant_repo.create_tenant_entity(tenant, tenant_entity_dto)

        return tenant_entity

    async def __create_tenant_entity_user(self, tenant_entity: TenantEntity, user: dict[str, Any]) -> None:
        tenant_entity_user_data = {"user_id": user["id"], "tenant_entity_id": tenant_entity.id}
        tenant_entity_user_dto = TenantEntityUserCreate.model_validate(tenant_entity_user_data)

        await self.tenant_repo.create_tenant_entity_user(tenant_entity_user_dto)
        return


@router.post("/onboard_tenant", status_code=201)
async def onboard_tenant(request: OnboardTenantRequest, db_session: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    try:
        await OnboardTenant(request=request, db_session=db_session).execute()
        await db_session.commit()
        return {"message": "Tenant onboarded successfully."}

    except RuntimeError as e:
        await db_session.rollback()
        raise AppBusinessLogicError(str(e)) from e

    except Exception as e:
        await db_session.rollback()
        raise AppError(str(e)) from e
