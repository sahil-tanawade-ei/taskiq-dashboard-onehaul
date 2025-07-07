from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends
from pydantic import EmailStr
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from starlette.requests import Request

from app.constants.enums.tenant_enums import TenantUserPlatformModes, TenantUserLoginMethods
from app.dependencies.auth_headers import auth_dependency
from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_schema import BaseSchema
from app.services.tenant.helpers.tenant_helper import TenantHelper
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository


# ============ Filterable Fields ============

class DirectFilterFields(BaseSchema):
    is_blocked: Optional[bool] = None
    onboarding_state: Optional[str] = None
    employment_entity_id: Optional[int] = None
    reporting_manager_id: Optional[int] = None
    is_exclusive: Optional[bool] = None


class IndirectFilterFields(BaseSchema):
    email: Optional[EmailStr] = None
    allowed_login_methods: Optional[List[TenantUserLoginMethods]] = None
    allowed_platform_modes: Optional[List[TenantUserPlatformModes]] = None
    search_query: Optional[str] = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========

class ListTenantUsersRequestDto(BaseSchema):
    filters: AllowedFilterFields | None = None
    page: int = 1
    page_limit: int = 20
    sort_by: str = "created_at"
    sort_order: str = "desc"
    pagination_data_required: bool = False


class ListTenantUsersResponseDto(BaseSchema):
    data: List[Dict[str, Any]]
    total_count: int
    page: int
    page_limit: int
    total_pages: int


# ========= Logic Layer =========

class ListTenantUsers(BaseApiHandler):
    def __init__(self, request_dto: ListTenantUsersRequestDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_user_repo = TenantUserRepository(self.db_session)

    async def execute(self) -> ListTenantUsersResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit

        query = select(TenantUser).options(
            selectinload(TenantUser.user),
            selectinload(TenantUser.employment_entity),
            selectinload(TenantUser.reporting_manager)
        )

        query = self.tenant_user_repo.apply_direct_filter(
            query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )

        query = self.tenant_user_repo.apply_indirect_filter(
            query, filters, allowed_fields=IndirectFilterFields.model_fields.keys()
        )

        total_count = await self.tenant_user_repo.find_total_count_by_query(query=query)
        tenant_users = await self.tenant_user_repo.execute_query(query=query)

        return ListTenantUsersResponseDto(
            data=TenantHelper.serialize_tenant_users(tenant_users),
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit
        )


# ========= API Route =========

router = APIRouter(dependencies=[Depends(auth_dependency)])


@router.post("/list_tenant_users", response_model=ListTenantUsersResponseDto)
async def list_tenant_users(request: Request, request_dto: ListTenantUsersRequestDto):
    db_session = request.state.db_session
    return await ListTenantUsers(request_dto, db_session).execute()
