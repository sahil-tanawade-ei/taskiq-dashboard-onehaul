from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema


class DirectFilterFields(BaseSchema):
    pass

class IndirectFilterFields(BaseSchema):
    search_query: str | None = None

class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass
class ListCommodityGroupTagsRequestDto(BaseListRequestDto):
    filters: AllowedFilterFields | None = None

class ListCommodityGroupTagsRead(BaseSchema):
    tag: str | None = None
    
class ListCommodityGroupTagsResponseDto(BaseListResponseDto):
    data: list[ListCommodityGroupTagsRead] | None = None