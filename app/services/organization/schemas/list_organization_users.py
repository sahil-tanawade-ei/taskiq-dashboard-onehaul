from typing import Any, Optional, List

from app.extensions.base_schema import BaseSchema
from app.services.organization.models.organization_user import OrganizationUser
from app.services.organization.schemas.organization_user import CreateOrganizationModalUser
from app.services.organization.schemas.organization_user import ReadOrganizationModalUser


class DirectFilterFields(BaseSchema):
    id: int | None = None
    user_id: int | None = None
    organization_id: int | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None

class AllFilterFields(DirectFilterFields, IndirectFilterFields):
    pass

class ListOrganizationUsersRequestDto(BaseSchema):
    filters: AllFilterFields | None = None
    page: int = 1
    page_limit: int = 20
    sort_by: str = "created_at"
    sort_order: str = "desc"
    pagination_data_required: bool = False

class ListOrganizationUsersResponseDto(BaseSchema):
    data: Optional[List[ReadOrganizationModalUser]] | None = None
    total_count: int
    page: int
    page_limit: int
    total_pages: int