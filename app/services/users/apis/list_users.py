from typing import Any, Dict, List, Optional, Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
from sqlalchemy.orm import selectinload
from starlette.requests import Request

from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_schema import BaseSchema
from app.services.users.models.user import User
from app.services.users.repositories.user_repository import UserRepository

# ========= Filterable Fields =========
DIRECT_FILTERS = ["is_blocked", "state", "tenant_id", "is_exclusive"]
INDIRECT_FILTERS = ["email"]

# ========= DTOs =========

class ListUsersRequestDto(BaseSchema):
    filters: dict[str, Any]
    page: int = 1
    page_limit: int = 20
    sort_by: str = "created_at"
    sort_order: str = "desc"
    pagination_data_required: bool = False


class ListUsersResponseDto(BaseSchema):
    data: List[Dict[str, Any]]
    total_count: int
    page: int
    page_limit: int
    total_pages: int


# ========= Logic Layer =========

class ListUsers(BaseApiHandler):
    def __init__(self, request_dto: ListUsersRequestDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.user_repo = UserRepository(self.db_session)

    async def execute(self) -> ListUsersResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit

        query = select(User)

        query = self.user_repo.apply_direct_filter(query, filters, allowed_fields=DIRECT_FILTERS)
        query = self.user_repo.apply_indirect_filter(query, filters, allowed_fields=INDIRECT_FILTERS)

        count_query = query.with_only_columns(func.count(User.id)).order_by(None)
        result = await self.db_session.execute(count_query)
        total_count = result.scalar_one()

        query = query.offset((page - 1) * page_limit).limit(page_limit)
        result = await self.db_session.execute(query)
        users = result.scalars().all()

        return ListUsersResponseDto(
            data=self._serialize_users(users),
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit
        )

    @staticmethod
    def _serialize_users(users) -> List[Dict[str, Any]]:
        return [
            {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "created_at": user.created_at.isoformat(),
                "updated_at": user.updated_at.isoformat(),
            }
            for user in users
        ]


# ========= Query Filter Dependency =========

def parse_filters(
        state: Optional[str] = Query(None),
        email: Optional[str] = Query(None)
) -> Dict[str, Any]:
    filter_params = {
        "state": state,
        "email": email
    }
    return {k: v for k, v in filter_params.items() if v is not None}


# ========= API Route =========

router = APIRouter()


@router.get("/list_users", response_model=ListUsersResponseDto)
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

    request_dto = ListUsersRequestDto(
        filters=filters,
        page=page,
        page_limit=page_limit,
        sort_by=sort_by,
        sort_order=sort_order,
        pagination_data_required=pagination_data_required,
    )

    return await ListUsers(request_dto, db_session).execute()
