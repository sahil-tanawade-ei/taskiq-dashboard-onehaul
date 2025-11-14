from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema


class AllowedFilterFields(BaseSchema):
    search: str | None = None


class ListTenantChargeCodeTagsRequestDto(BaseListRequestDto):
    filters: AllowedFilterFields | None = None


class ListTenantChargeCodeTagsResponseDto(BaseListResponseDto):
    data: list[dict] | None = None
