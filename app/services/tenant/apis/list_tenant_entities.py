from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
from starlette.requests import Request

from app.dependencies.auth_headers import auth_dependency
from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_repository import BaseRepository
from app.extensions.base_schema import BaseSchema
from app.services.tenant.models.tenant_entity import TenantEntity
from app.services.tenant.repositories.tenant_entity_repository import TenantEntityRepository


# ============ Filterable Fields ============
class DirectFilterFields(BaseSchema):
    id: Optional[int] | None = None
    short_name: Optional[str] | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========

class ListTenantEntitiesRequestDto(BaseSchema):
    filters: AllowedFilterFields | None = None
    page: int = 1
    page_limit: int = 20
    sort_by: str = "created_at"
    sort_order: str = "desc"
    pagination_data_required: bool = False


class ListTenantEntitiesResponseDto(BaseSchema):
    data: List[Dict[str, Any]]
    total_count: int
    page: int
    page_limit: int
    total_pages: int


# ========= Logic Layer =========

class ListTenantEntities(BaseApiHandler):
    def __init__(self, request_dto: ListTenantEntitiesRequestDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_entity_repo = TenantEntityRepository(db_session=db_session)

    async def execute(self) -> ListTenantEntitiesResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit

        query = select(TenantEntity)

        query = self.tenant_entity_repo.apply_direct_filter(
            query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )

        query = self.tenant_entity_repo.apply_indirect_filter(query, filters, IndirectFilterFields.model_fields.keys())

        total_count = await self.tenant_entity_repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)
        tenant_entities = await self.tenant_entity_repo.execute_query(query=query)

        return ListTenantEntitiesResponseDto(
            data=self._serialize_tenant_entities(tenant_entities),
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )

    @staticmethod
    def _serialize_tenant_entities(tenant_entities) -> List[Dict[str, Any]]:
        return [
            {
                "id": tu.id,
                "short_name": tu.short_name,
                "legal_name": tu.legal_name
            }
            for tu in tenant_entities
        ]


# ========= API Route =========

router = APIRouter(dependencies=[Depends(auth_dependency)])


@router.post("/list_tenant_entities", response_model=ListTenantEntitiesResponseDto)
async def list_tenant_entities(request: Request, request_dto: ListTenantEntitiesRequestDto):
    db_session = request.state.db_session
    return await ListTenantEntities(request_dto, db_session).execute()
