from typing import Optional, List

from pydantic import EmailStr

from app.constants.enums.organization_enums import OrganizationState
from app.extensions.base_schema import BaseSchema, BaseListResponseDto, BaseListRequestDto
from app.services.organization.schemas.organization_user import OrganizationUserRead, OrganizationUserWithUserRead
from app.services.users.schemas.user_schema import UserRead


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
