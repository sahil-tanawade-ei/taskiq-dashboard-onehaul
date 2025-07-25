from typing import Optional, List

from app.extensions.base_schema import BaseSchema, BaseListResponseDto
from app.services.organization.schemas.organization import ReadOrganizationModal
from app.services.organization.schemas.organization_user import  ReadOrganizationUserModal
from app.services.users.schemas.user_schema import UserRead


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
    include_entities: Optional[List[str]] = None

class LisOrganizationRead(ReadOrganizationUserModal):
    organization: ReadOrganizationModal | None = None
    users: UserRead | None = None

class ListOrganizationUsersResponseDto(BaseListResponseDto):
    data: list[LisOrganizationRead] | None = None
