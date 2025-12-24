from pydantic import computed_field
from utility_app.constants.enums.global_enums import ServiceType, TradeType

from app.constants.enums.rms_enums import (
    SeaFclFreightRateMovementType,
    SeaFclFreightRateServiceApplicableAt,
    SeaFclFreightRateState,
    SeaFclFreightRateTransportationMode,
    TripType,
)
from app.extensions.base_schema import BaseSchema
from app.services.commodities.schemas.tenant_commodities import TenantCommodityReadSummary
from app.services.containers.schemas.tenant_container import TenantContainerReadSummary
from app.services.locations.schemas.tenant_location import ListTenantLocationRead
from app.services.operators.schemas.tenant_operator import TenantOperatorReadSummary
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_service import (
    SeaFclFreightRateServiceReadSummary,
)


class GetSeaFclFreightRateRequest(BaseSchema):
    id: int


class GetSeaFclFreightRateResponse(BaseSchema):
    id: int
    serial_id: int
    rate_detail_id: int
    movement_type: SeaFclFreightRateMovementType
    movement_via_location: ListTenantLocationRead | None = None
    movement_via_locations: list[ListTenantLocationRead] | None = None

    # Origin locations
    origin_location: ListTenantLocationRead
    origin_trip_type_mode1: TripType | None = None
    origin_leg1_location: ListTenantLocationRead | None = None
    origin_main_port: ListTenantLocationRead | None = None
    origin_trip_type_mode2: TripType | None = None

    # Destination locations
    destination_main_port: ListTenantLocationRead | None = None
    destination_leg1_location: ListTenantLocationRead | None = None
    destination_trip_type_mode1: TripType | None = None
    destination_location: ListTenantLocationRead
    destination_trip_type_mode2: TripType | None = None

    operator: TenantOperatorReadSummary
    commodity: TenantCommodityReadSummary
    container: TenantContainerReadSummary
    trade_type: TradeType
    services: list[SeaFclFreightRateServiceReadSummary]
    state: SeaFclFreightRateState
    current_version_id: int | None = None
    rate_source_id: str | None = None

    @computed_field
    def origin_location1(self) -> ListTenantLocationRead:
        return self.origin_location

    @computed_field
    def origin_location2(self) -> ListTenantLocationRead | None:
        if self.origin_leg1_location is not None:
            return self.origin_leg1_location

        if self.origin_main_port.id != self.origin_location.id:
            return self.origin_main_port
        return None

    @computed_field
    def origin_location3(self) -> ListTenantLocationRead | None:
        if self.origin_leg1_location is not None:
            return self.origin_main_port
        return None

    @computed_field
    def destination_location1(self) -> ListTenantLocationRead:
        return self.destination_location

    @computed_field
    def destination_location2(self) -> ListTenantLocationRead | None:
        if self.destination_leg1_location is not None:
            return self.destination_leg1_location

        if self.destination_main_port.id != self.destination_location.id:
            return self.destination_main_port
        return None

    @computed_field
    def destination_location3(self) -> ListTenantLocationRead | None:
        if self.destination_leg1_location is not None:
            return self.destination_main_port
        return None

    @computed_field
    def origin_transportation_mode1(self) -> SeaFclFreightRateTransportationMode | None:
        for service in self.services:
            if service.service_type == ServiceType.HAULAGE_FREIGHT and service.applicability == SeaFclFreightRateServiceApplicableAt.ORIGIN.value and service.transportation_leg == 1:
                return service.transportation_mode
        return None

    @computed_field
    def origin_transportation_mode2(self) -> SeaFclFreightRateTransportationMode | None:
        for service in self.services:
            if service.service_type == ServiceType.HAULAGE_FREIGHT and service.applicability == SeaFclFreightRateServiceApplicableAt.ORIGIN.value and service.transportation_leg == 2:
                return service.transportation_mode
        return None

    @computed_field
    def destination_transportation_mode1(self) -> SeaFclFreightRateTransportationMode | None:
        for service in self.services:
            if service.service_type == ServiceType.HAULAGE_FREIGHT and service.applicability == SeaFclFreightRateServiceApplicableAt.DESTINATION.value and service.transportation_leg == 1:
                return service.transportation_mode
        return None

    @computed_field
    def destination_transportation_mode2(self) -> SeaFclFreightRateTransportationMode | None:
        for service in self.services:
            if service.service_type == ServiceType.HAULAGE_FREIGHT and service.applicability == SeaFclFreightRateServiceApplicableAt.DESTINATION.value and service.transportation_leg == 2:
                return service.transportation_mode
        return None
