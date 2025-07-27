from app.extensions.base_schema import BaseSchema, BaseListRequestDto, BaseListResponseDto
from app.services.organization.schemas.organization import OrganizationRead


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========

class ListOrganizationsRequestDto(BaseListRequestDto):
    filters: AllFilterFields | None = None


class ListOrganizationsResponseDto(BaseListResponseDto):
    data: list[OrganizationRead] = []
