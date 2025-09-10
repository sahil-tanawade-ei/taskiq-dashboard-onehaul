from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========

class ListTenantProductSeatsRequestDto(BaseListRequestDto):
    filters: AllowedFilterFields | None = None


class ListTenantProductSeatsResponseDto(BaseListResponseDto):
    pass
