from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_requirement_schema import \
    ListSearchSeaFclFreightRequirementRead


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    search_id: int | list[int] | None = None


class IndirectFilterFields(BaseSchema):
    pass


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


class ListSearchSeaFclFreightRequirementsRequest(BaseListRequestDto):
    filters: AllowedFilterFields | None = None


class ListSearchSeaFclFreightRequirementsResponse(BaseListResponseDto):
    data: list[ListSearchSeaFclFreightRequirementRead] = []
