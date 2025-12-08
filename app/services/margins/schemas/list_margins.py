from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.constants.enums.margin_enums import MarginType, MarginApplicability, MarginState
from utility_app.constants.enums.global_enums import ServiceType
from app.services.margins.schemas.margin import MarginReadSummary

class ListMarginsResponseDto(BaseListResponseDto):
    data: list[MarginReadSummary] = []
    total_count: int
    page: int
    page_limit: int
    total_pages: int


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    service_type: ServiceType | list[ServiceType] | None = None
    margin_type: MarginType | list[MarginType] | None = None
    margin_applicability: MarginApplicability | list[MarginApplicability] | None = None
    rate_owning_tenant_entity_ids: list[int] | None = None
    rate_type: str | None = None
    state: MarginState | list[MarginState] | None = None


class IndirectFilterFields(BaseSchema):
    pass


class AllowedFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


class ListMarginsRequestDto(BaseListRequestDto):
    filters: DirectFilterFields | None = None
    sort_by: str | None = None
    sort_order: str | None = None