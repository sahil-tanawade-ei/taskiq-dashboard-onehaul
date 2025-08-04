

from app.constants.enums.organization_enums import OrganizationState
from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.organization.schemas.organization_user import OrganizationUserWithUserRead


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    state: OrganizationState | list[OrganizationState] | None = None
    user_id: int | list[int] | None = None
    organization_id: int | list[int] | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


class ListOrganizationUsersRequestDto(BaseListRequestDto):
    filters: AllFilterFields | None = None


class ListOrganizationUsersResponseDto(BaseListResponseDto):
    data: list[OrganizationUserWithUserRead] = []
