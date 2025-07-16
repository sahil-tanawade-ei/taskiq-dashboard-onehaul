from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    name: str | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


# ========= DTOs =========

class ListLocationsRequestDto(BaseListRequestDto):
    filters: AllowedFilterFields | None = None


class ListLocationsResponseDto(BaseListResponseDto):
    pass
