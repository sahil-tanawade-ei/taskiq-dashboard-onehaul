from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema


class DirectFilterFields(BaseSchema):
    pass

class IndirectFilterFields(BaseSchema):
    search_query: str | None = None

class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass
class ListClusterLocationsTagsRequestDto(BaseListRequestDto):
    filters: AllowedFilterFields | None = None

class ListLocationWithMappingRead(BaseSchema):
    tag: str | None = None
    
class ListClusterLocationsTagsResponseDto(BaseListResponseDto):
    data: list[ListLocationWithMappingRead] | None = None