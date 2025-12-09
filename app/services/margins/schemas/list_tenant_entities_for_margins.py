from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.constants.enums.margin_enums import MarginType, MarginApplicability
from utility_app.constants.enums.global_enums import ServiceType
from app.constants.enums.margin_enums import RateType


class DirectFilterFields(BaseSchema):
    search_query: str | None = None
    margin_type: MarginType | None = None
    service_type: ServiceType | None = None
    margin_applicability: MarginApplicability | None = None
    rate_type: RateType | None = None


class IndirectFilterFields(BaseSchema):
    pass


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


class ListTenantEntitiesForMarginsRequestDto(BaseListRequestDto):
    filters: AllowedFilterFields | None = None


class ListTenantEntitiesForMarginsResponseDto(BaseListResponseDto):
    pass

