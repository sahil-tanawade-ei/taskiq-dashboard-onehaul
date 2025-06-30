from typing import Any, List, Optional

from fastapi import APIRouter, Query, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
from sqlalchemy.orm import selectinload
from starlette.requests import Request

from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_schema import BaseSchema
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository

# ========== Filters ==========
DIRECT_FILTERS = ["id", "is_blocked", "state", "tenant_id", "is_exclusive"]
INDIRECT_FILTERS = ["email"]


# ========== List Tenant Users Request/Response DTOs ==========

class ListTenantUsersRequestDto(BaseSchema):
    filters: dict = {}
    page: int = 1
    page_limit: int = 20
    sort_by: str = "created_at"
    sort_order: str = "desc"
    pagination_data_required: bool = False


class ListTenantUsersResponseDto(BaseSchema):
    data: List[dict]
    total_count: int
    page: int
    page_limit: int
    total_pages: int


# ========== List Tenant Users - Logic Layer  ==========

class ListTenantUsers(BaseApiHandler):
    def __init__(self, request_dto: ListTenantUsersRequestDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_user_repo = TenantUserRepository(self.db_session)

    async def execute(self) -> ListTenantUsersResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit

        # Base query with eager load of related User model
        query = select(TenantUser).options(selectinload(TenantUser.user))

        # Apply filters
        query = self.tenant_user_repo.apply_direct_filter(query, filters, allowed_fields=DIRECT_FILTERS)
        query = self.tenant_user_repo.apply_indirect_filter(query, filters, allowed_fields=INDIRECT_FILTERS)

        # Total count (for pagination)
        count_query = query.with_only_columns(func.count()).order_by(None)
        result = await self.db_session.execute(count_query)
        total_count = result.scalar_one()

        # Apply pagination
        offset = (page - 1) * page_limit
        query = query.offset(offset).limit(page_limit)

        result = await self.db_session.execute(query)
        tenant_users = result.scalars().all()

        # Transform to plain dicts
        tenant_users_data = self.__get_tenant_users_data(tenant_users)

        return ListTenantUsersResponseDto(
            data=tenant_users_data,
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit
        )

    @staticmethod
    def __get_tenant_users_data(tenant_users) -> List[dict[str, Any]]:
        return [
            {
                "id": tenant_user.id,
                "name": tenant_user.user.name,
                "email": tenant_user.user.email,
                "is_blocked": tenant_user.is_blocked,
                "allowed_platform_modes": tenant_user.allowed_platform_modes,
                "state": tenant_user.state,
                "onboarding_state": tenant_user.onboarding_state,
                "tenant_id": tenant_user.tenant_id,
                "is_exclusive": tenant_user.is_exclusive,
                "created_at": tenant_user.created_at.isoformat(),
                "updated_at": tenant_user.updated_at.isoformat(),
            }
            for tenant_user in tenant_users
        ]


# ========== List Tenant Users Api Handler ==========

router = APIRouter()


def parse_filters(**kwargs) -> dict:
    filters = {}

    for field in DIRECT_FILTERS:
        value = kwargs.get(field)
        if value is not None:
            filters[field] = value

    for field in INDIRECT_FILTERS:
        value = kwargs.get(field)
        if value is not None:
            filters[field] = value

    return filters


@router.get("/list_tenant_users", response_model=ListTenantUsersResponseDto)
async def list_tenant_users(
        request: Request,
        page: int = Query(1, ge=1),
        page_limit: int = Query(20, ge=1, le=100),
        sort_by: str = Query("created_at"),
        sort_order: str = Query("desc", regex="^(asc|desc)$", description="Sort order"),
        pagination_data_required: bool = Query(False),
        filters: dict = Depends(parse_filters)
):
    db_session = request.state.db_session

    request_dto = ListTenantUsersRequestDto(
        filters=filters,
        page=page,
        page_limit=page_limit,
        sort_by=sort_by,
        sort_order=sort_order,
        pagination_data_required=pagination_data_required
    )

    handler = ListTenantUsers(request_dto, db_session)
    return await handler.execute()
