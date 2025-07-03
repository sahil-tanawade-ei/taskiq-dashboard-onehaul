from typing import Any

from fastapi import APIRouter, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from starlette.requests import Request

from app.constants.enums.tenant_enums import TenantUserPlatformModes, TenantUserLoginMethods
from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_schema import BaseSchema
from app.services.tenant.helpers.tenant_helper import TenantHelper
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository


# ========= DTOs =========
class GetTenantUserRequestDto(BaseSchema):
    tenant_user_id: int


# ========= Logic Layer =========
class GetTenantUser(BaseApiHandler):
    def __init__(self, request_dto: GetTenantUserRequestDto, db_session: AsyncSession):
        self.db_session = db_session
        self.request_dto = request_dto
        self.tenant_user_repo = TenantUserRepository(self.db_session)

    async def execute(self):
        query = select(TenantUser).options(
            selectinload(TenantUser.user),
            selectinload(TenantUser.employment_entity),
            selectinload(TenantUser.reporting_manager)
        )

        query = query.where(TenantUser.id == self.request_dto.tenant_user_id)

        tenant_users = await self.tenant_user_repo.execute_query(query=query)

        return TenantHelper.serialize_tenant_users(tenant_users)[0]


# ========== Api Handler ==========

router = APIRouter()


@router.get("/get_tenant_user")
async def get_tenant_user(request: Request, tenant_user_id: int = Query()):
    db_session = request.state.db_session

    request_dto = GetTenantUserRequestDto(tenant_user_id=tenant_user_id)
    handler = GetTenantUser(request_dto, db_session)
    return await handler.execute()
