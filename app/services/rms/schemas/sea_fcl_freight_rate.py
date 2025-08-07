from datetime import datetime

from pydantic import model_validator
from utility_app.constants.enums.global_enums import TradeType

from app.constants.enums.rms_enums import (
    SeaFclFreightRateMovementType,
    SeaFclFreightRateState,
    SeaFclFreightRateTransportationMode, SeaFclFreightRateValidityBasis,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_schema import BaseSchema
from app.services.commodities.schemas.tenant_commodities import TenantCommodityReadSummary
from app.services.containers.schemas.tenant_container import TenantContainerReadSummary
from app.services.locations.schemas.tenant_location import TenantLocationReadSummary, ListTenantLocationRead, \
    TenantLocationRead
from app.services.operators.schemas.tenant_operator import TenantOperatorReadSummary
from app.services.rms.schemas.sea_fcl_freight_rate_service import SeaFclFreightRateServiceReadSummary
from app.services.users.schemas.user_schema import UserReadSummary


class BaseSeaFclFreightRate(BaseSchema):
    rate_detail_id: int
    movement_type: SeaFclFreightRateMovementType
    movement_via_location_id: int | None = None
    origin_location_id: int
    origin_transportation_mode_leg1: SeaFclFreightRateTransportationMode | None = None
    pol_location_id1: int | None = None
    origin_transportation_mode_leg2: SeaFclFreightRateTransportationMode | None = None
    pol_location_id2: int | None = None
    pod_location_id1: int | None = None
    pod_transportation_mode_leg1: SeaFclFreightRateTransportationMode | None = None
    pod_location_id2: int | None = None
    pod_transportation_mode_leg2: SeaFclFreightRateTransportationMode | None = None
    destination_location_id: int
    operator_id: int
    commodity_id: int
    container_id: int
    trade_type: TradeType

    @model_validator(mode="after")
    def validate_transportation_modes(self):
        if self.origin_transportation_mode_leg1 and self.pol_location_id1 is None:
            raise AppValidationError(
                "POL Location ID 1 must be provided if origin transportation mode leg 1 is specified"
            )
        if self.origin_transportation_mode_leg2 and self.pol_location_id2 is None:
            raise AppValidationError(
                "POL Location ID 2 must be provided if origin transportation mode leg 2 is specified"
            )

        if self.pod_transportation_mode_leg1 and self.pod_location_id1 is None:
            raise AppValidationError(
                "POD Location ID 1 must be provided if POD transportation mode leg 1 is specified"
            )
        if self.pod_transportation_mode_leg2 and self.pod_location_id2 is None:
            raise AppValidationError(
                "POD Location ID 2 must be provided if POD transportation mode leg 2 is specified"
            )
        return self


class SeaFclFreightRateCreate(BaseSeaFclFreightRate):
    state: SeaFclFreightRateState = SeaFclFreightRateState.CREATED


class SeaFclFreightRateRead(BaseSeaFclFreightRate):
    id: int
    serial_id: int
    state: SeaFclFreightRateState


class SeaFclFreightRateReadSummary(BaseSchema):
    id: int
    serial_id: int


class SeaFclFreightRateValidities(BaseSchema):
    validity_start_date: datetime | None = None
    validity_end_date: datetime | None = None
    validity_basis: SeaFclFreightRateValidityBasis | None = None


class SeaFclFreightRateTotalPrice(BaseSchema):
    total_price: float
    currency: str | None = None
    unit: str | None = None


class ListSeaFclFreightRateRead(BaseSchema):
    id: int
    serial_id: int
    rate_detail_id: int
    version_number: float
    rate_validities: SeaFclFreightRateValidities | None = None
    origin_seaport: ListTenantLocationRead
    destination_seaport: ListTenantLocationRead
    origin_location: TenantLocationRead | None = None
    destination_location: TenantLocationRead | None = None
    services: list[SeaFclFreightRateServiceReadSummary] = []
    operator: TenantOperatorReadSummary
    commodity: TenantCommodityReadSummary
    container: TenantContainerReadSummary
    total_freight_price: SeaFclFreightRateTotalPrice
    total_price: SeaFclFreightRateTotalPrice
    added_by_user: UserReadSummary


class SeaFclFreightRateUpdate(BaseSchema):
    movement_type: SeaFclFreightRateMovementType | None = None
    movement_via_location_id: int | None = None
    origin_location_id: int | None = None
    origin_transportation_mode_leg1: SeaFclFreightRateTransportationMode | None = None
    pol_location_id1: int | None = None
    origin_transportation_mode_leg2: SeaFclFreightRateTransportationMode | None = None
    pol_location_id2: int | None = None
    pod_location_id1: int | None = None
    pod_transportation_mode_leg1: SeaFclFreightRateTransportationMode | None = None
    pod_location_id2: int | None = None
    pod_transportation_mode_leg2: SeaFclFreightRateTransportationMode | None = None
    destination_location_id: int | None = None
    operator_id: int | None = None
    commodity_id: int | None = None
    container_id: int | None = None
    trade_type: TradeType | None = None
