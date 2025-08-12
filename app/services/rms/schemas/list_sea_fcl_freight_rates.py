from datetime import datetime

from pydantic import Field, computed_field
from utility_app.constants.enums.global_enums import ServiceType
from utility_app.constants.enums.location_enums import LocationFacilityType

from app.constants.enums.rms_enums import (
    SeaFclFreightRateChargeState,
    SeaFclFreightRateState,
)
from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.commodities.schemas.tenant_commodities import TenantCommodityReadSummary
from app.services.containers.schemas.tenant_container import TenantContainerReadSummary
from app.services.locations.schemas.tenant_location import ListTenantLocationRead
from app.services.operators.schemas.tenant_operator import TenantOperatorReadSummary
from app.services.rms.schemas.rate_detail import RateDetailReadSummary
from app.services.rms.schemas.sea_fcl_freight_rate_service import (
    SeaFclFreightRateServiceReadSummaryWithCharges,
)
from app.services.rms.schemas.sea_fcl_freight_rate_version import (
    SeaFclFreightRateVersionRead,
    SeaFclFreightRateVersionValidities,
)
from app.services.users.schemas.user_schema import UserReadSummary
from app.utils.currency_conversion import get_converted_amount


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    serial_id: int | list[int] | None = None
    rate_detail_id: int | list[int] | None = None
    origin_location_id: int | list[int] | None = None
    destination_location_id: int | list[int] | None = None
    pol_location_id1: int | list[int] | None = None
    pod_location_id1: int | list[int] | None = None
    pol_location_id2: int | list[int] | None = None
    pod_location_id2: int | list[int] | None = None
    operator_id: int | list[int] | None = None
    commodity_id: int | list[int] | None = None
    container_id: int | list[int] | None = None
    organization_id: int | list[int] | None = None
    state: SeaFclFreightRateState | list[SeaFclFreightRateState] | None = None


class RequestValidityOverlap(BaseSchema):
    validity_start_date: datetime
    validity_end_date: datetime


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None
    except_ids: list[int] | None = None
    validity_overlap: RequestValidityOverlap | None = None


class AllFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


class ListSeaFclFreightRateRequest(BaseListRequestDto):
    page_limit: int = 10
    filters: AllFilterFields | None = None


class ListSeaFclFreightRateTotalPriceRead(BaseSchema):
    total_price: float
    currency: str | None = None
    unit: str = "per_container"


class ListSeaFclFreightRateRead(BaseSchema):
    id: int
    serial_id: int
    rate_detail_id: int
    state: SeaFclFreightRateState

    origin_location_data: ListTenantLocationRead | None = Field(default=None, alias="origin_location", exclude=True)
    destination_location_data: ListTenantLocationRead | None = Field(default=None, alias="destination_location",
                                                                     exclude=True)
    pol_location1: ListTenantLocationRead | None = Field(default=None, exclude=True)
    pol_location2: ListTenantLocationRead | None = Field(default=None, exclude=True)
    pod_location1: ListTenantLocationRead | None = Field(default=None, exclude=True)
    pod_location2: ListTenantLocationRead | None = Field(default=None, exclude=True)

    operator: TenantOperatorReadSummary
    commodity: TenantCommodityReadSummary
    container: TenantContainerReadSummary

    current_rate_services: list[SeaFclFreightRateServiceReadSummaryWithCharges] = Field(default_factory=list,
                                                                                        alias="services")
    current_rate_version: SeaFclFreightRateVersionRead = Field(..., exclude=True)
    rate_detail: RateDetailReadSummary = Field(..., exclude=True)
    updated_at: datetime | None = None

    @computed_field
    def version_number(self) -> float:
        return self.current_rate_version.version_number

    @computed_field
    def rate_validities(self) -> SeaFclFreightRateVersionValidities | None:
        return (
            SeaFclFreightRateVersionValidities.model_validate(self.current_rate_version)
            if self.current_rate_version else None
        )

    @computed_field
    def origin_seaport(self) -> ListTenantLocationRead | None:
        if self.origin_location_data and self.origin_location_data.facility_type == LocationFacilityType.SEAPORT.value:
            return self.origin_location_data
        if self.pol_location1 and self.pol_location1.facility_type == LocationFacilityType.SEAPORT.value:
            return self.pol_location1
        if self.pol_location2 and self.pol_location2.facility_type == LocationFacilityType.SEAPORT.value:
            return self.pol_location2
        return None

    @computed_field
    def destination_seaport(self) -> ListTenantLocationRead | None:
        if self.destination_location_data and self.destination_location_data.facility_type == LocationFacilityType.SEAPORT.value:
            return self.destination_location_data
        if self.pod_location1 and self.pod_location1.facility_type == LocationFacilityType.SEAPORT.value:
            return self.pod_location1
        if self.pod_location2 and self.pod_location2.facility_type == LocationFacilityType.SEAPORT.value:
            return self.pod_location2
        return None

    @computed_field
    def origin_location(self) -> ListTenantLocationRead | None:
        if self.origin_location_data and self.origin_location_data.facility_type != LocationFacilityType.SEAPORT.value:
            return self.origin_location_data
        return None

    @computed_field
    def destination_location(self) -> ListTenantLocationRead | None:
        if self.destination_location_data and self.destination_location_data.facility_type != LocationFacilityType.SEAPORT.value:
            return self.destination_location_data
        return None

    @computed_field
    def total_freight_price(self) -> ListSeaFclFreightRateTotalPriceRead | None:
        main_currency = "USD"
        freight_services = [
            s for s in self.current_rate_services
            if s.service_type == ServiceType.SEA_FCL_FREIGHT.value
        ]
        if not freight_services:
            return None

        charges = freight_services[0].sea_fcl_freight_rate_charges
        total = sum(
            get_converted_amount(c.value, c.currency, main_currency)
            for c in charges
            if c and c.state == SeaFclFreightRateChargeState.ACTIVE.value
        )
        return ListSeaFclFreightRateTotalPriceRead(total_price=total, currency=main_currency)

    @computed_field
    def total_price(self) -> ListSeaFclFreightRateTotalPriceRead:
        main_currency = "USD"
        total = sum(
            get_converted_amount(c.value, c.currency, main_currency)
            for s in self.current_rate_services
            for c in s.sea_fcl_freight_rate_charges
            if c and c.state == SeaFclFreightRateChargeState.ACTIVE.value
        )
        return ListSeaFclFreightRateTotalPriceRead(total_price=total, currency=main_currency)

    @computed_field
    def added_by_user(self) -> UserReadSummary:
        return self.rate_detail.added_by_user


class ListSeaFclFreightRateResponse(BaseListResponseDto):
    data: list[ListSeaFclFreightRateRead] = []
