from datetime import datetime

from pydantic import computed_field
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import SeaFclFreightRateMovementType
from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.currencies.schemas.tenant_currency import TenantCurrencyRead
from app.services.operators.schemas.tenant_operator import TenantOperatorRead
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_rate_card_schema import (
    SearchSeaFclFreightRateCardRead,
)
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_routes_schema import (
    SearchSeaFclFreightRoutesSummary,
)
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_service_schema import (
    SearchSeaFclFreightServiceSummary,
)


class DirectFilterFields(BaseSchema):
    search_id: int
    requirement_id: int | None = None


class IndirectFilterFields(BaseSchema):
    movement_type: list[SeaFclFreightRateMovementType] | SeaFclFreightRateMovementType | None = None
    validity_start_date: datetime | None = None
    validity_end_date: datetime | None = None
    min_fcl_per_container_price: float | None = None
    max_fcl_per_container_price: float | None = None
    included_services: list[str] | None = None
    operator_id: list[int] | int | None = None


class AllFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


class ListRateCardsRequest(BaseListRequestDto):
    filters: AllFilterFields | None = None


class WeekRange(BaseSchema):
    week_number: int
    start_date: datetime
    end_date: datetime


class ApplicableFilters(BaseSchema):
    week_ranges: list[WeekRange] = []
    movement_types: list[SeaFclFreightRateMovementType] = []
    operator_ids: list[int] = []


class ListRateCardsResponseObject(SearchSeaFclFreightRateCardRead):
    route_data: list[SearchSeaFclFreightRoutesSummary] = []
    services_data: list[SearchSeaFclFreightServiceSummary] = []
    operator_data: TenantOperatorRead | None = None
    movement_type: SeaFclFreightRateMovementType | None = SeaFclFreightRateMovementType.DIRECT
    primary_service: ServiceType = ServiceType.SEA_FCL_FREIGHT
    base_currency: TenantCurrencyRead | None = None

    @computed_field
    @property
    def shipment_amount_per_container(self) -> int:
        avg_shipment_amount = 0
        for service in self.services_data:
            unit_per_shipment_amount = service.all_services_total_amount / service.containers_count
            avg_shipment_amount += unit_per_shipment_amount
        return avg_shipment_amount


class ListRateCardsResponse(BaseListResponseDto):
    data: list = [ListRateCardsResponseObject]
    base_currency: TenantCurrencyRead | None = None
    primary_service_currency: TenantCurrencyRead | None = None
