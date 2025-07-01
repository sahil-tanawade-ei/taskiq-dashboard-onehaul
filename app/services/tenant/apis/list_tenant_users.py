from typing import Any, Dict, List, Optional, Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
from sqlalchemy.orm import selectinload
from starlette.requests import Request

from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_schema import BaseSchema
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository

# ========= Filterable Fields =========
DIRECT_FILTERS = ["is_blocked", "state", "tenant_id", "is_exclusive"]
INDIRECT_FILTERS = ["email"]


# ========= DTOs =========

class ListTenantUsersRequestDto(BaseSchema):
    filters: dict[str, Any]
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

        query = self.tenant_user_repo.apply_direct_filter(query, filters, allowed_fields=DIRECT_FILTERS)
        query = self.tenant_user_repo.apply_indirect_filter(query, filters, allowed_fields=INDIRECT_FILTERS)

        count_query = query.with_only_columns(func.count()).order_by(None)
        result = await self.db_session.execute(count_query)
        total_count = result.scalar_one()

        query = query.offset((page - 1) * page_limit).limit(page_limit)
        result = await self.db_session.execute(query)
        tenant_users = result.scalars().all()

        return ListTenantUsersResponseDto(
            data=self._serialize_tenant_users(tenant_users),
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )

    @staticmethod
    def _serialize_tenant_users(tenant_users) -> List[Dict[str, Any]]:
        return [
            {
                "id": tu.id,
                "tenant_id": tu.tenant_id,
                "name": tu.user.name,
                "email": tu.user.email,
                "employment_entity": {
                    "id": tu.employment_entity.id,
                    "legal_name": tu.employment_entity.legal_name,
                    "short_name": tu.employment_entity.short_name,
                },
                "reporting_manager": {
                    "id": tu.reporting_manager.id,
                    "name": tu.reporting_manager.name,
                    "email": tu.reporting_manager.email
                } if tu.reporting_manager else {},
                "is_blocked": tu.is_blocked,
                "allowed_platform_modes": tu.allowed_platform_modes,
                "state": tu.state,
                "onboarding_state": tu.onboarding_state,
                "allowed_login_methods": tu.allowed_login_methods,
                "is_exclusive": tu.is_exclusive,
                "created_at": tu.created_at.isoformat(),
                "updated_at": tu.updated_at.isoformat(),
            }
            for tu in tenant_users
        ]


# ========= Query Filter Dependency =========

def parse_filters(
        is_blocked: Optional[bool] = Query(None),
        state: Optional[str] = Query(None),
        tenant_id: Optional[int] = Query(None),
        is_exclusive: Optional[bool] = Query(None),
        email: Optional[str] = Query(None)
) -> Dict[str, Any]:
    filter_params = {
        "id": id,
        "is_blocked": is_blocked,
        "state": state,
        "tenant_id": tenant_id,
        "is_exclusive": is_exclusive,
        "email": email,
    }
    return {k: v for k, v in filter_params.items() if v is not None}


# ========= API Route =========

router = APIRouter()


@router.get("/list_tenant_users", response_model=ListTenantUsersResponseDto)
async def list_tenant_users(
        request: Request,
        page: Annotated[int, Query(ge=1)] = 1,
        page_limit: Annotated[int, Query(ge=1, le=100)] = 20,
        sort_by: Annotated[str, Query()] = "created_at",
        sort_order: Annotated[str, Query(pattern="^(asc|desc)$")] = "desc",
        pagination_data_required: Annotated[bool, Query()] = False,
        filters: Dict[str, Any] = Depends(parse_filters)
):
    db_session: AsyncSession = request.state.db_session

    request_dto = ListTenantUsersRequestDto(
        filters=filters,
        page=page,
        page_limit=page_limit,
        sort_by=sort_by,
        sort_order=sort_order,
        pagination_data_required=pagination_data_required,
    )

    return await ListTenantUsers(request_dto, db_session).execute()
