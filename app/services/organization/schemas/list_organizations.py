from typing import Any, Optional, List
from app.extensions.base_schema import BaseSchema
from app.services.organization.models.organization import Organization
from app.services.organization.schemas.organization import ReadOrganizationModal

class DirectFilterFields(BaseSchema):
    id: int | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None

class AllFilterFields(DirectFilterFields, IndirectFilterFields):
    pass

# ========= DTOs =========

class ListOrganizationsRequestDto(BaseSchema):
    filters: AllFilterFields | None = None
    page: int = 1
    page_limit: int = 20
    sort_by: str = "created_at"
    sort_order: str = "desc"
    pagination_data_required: bool = False
    include_entities: Optional[List[str]] = None



class ListOrganizationsResponseDto(BaseSchema):  # or BaseSchema if you extended BaseModel
    data: Optional[List[ReadOrganizationModal]] | None = None
    total_count: int
    page: int
    page_limit: int
    total_pages: int