from utility_app.constants.enums.global_enums import TradeType

from app.constants.enums.rms_enums import (
    SeaFclFreightRateMovementType,
    SeaFclFreightRateState,
    SeaFclFreightRateTransportationMode,
)
from app.extensions.base_schema import BaseSchema
from app.services.commodities.schemas.tenant_commodities import TenantCommodityReadSummary
from app.services.containers.schemas.tenant_container import TenantContainerReadSummary
from app.services.locations.schemas.tenant_location import ListTenantLocationRead
from app.services.operators.schemas.tenant_operator import TenantOperatorReadSummary
from app.services.rms.schemas.sea_fcl_freight_rate_service import (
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

    # Origin locations
    origin_location: ListTenantLocationRead
    origin_transportation_mode1: SeaFclFreightRateTransportationMode | None = None
    origin_leg1_location: ListTenantLocationRead | None = None
    origin_transportation_mode2: SeaFclFreightRateTransportationMode | None = None
    origin_main_port_location: ListTenantLocationRead | None = None

    # Destination locations
    destination_main_port_location: ListTenantLocationRead | None = None
    destination_transportation_mode1: SeaFclFreightRateTransportationMode | None = None
    destination_leg1_location: ListTenantLocationRead | None = None
    destination_transportation_mode2: SeaFclFreightRateTransportationMode | None = None
    destination_location: ListTenantLocationRead

    operator: TenantOperatorReadSummary
    commodity: TenantCommodityReadSummary
    container: TenantContainerReadSummary
    trade_type: TradeType
    services: list[SeaFclFreightRateServiceReadSummary]
    state: SeaFclFreightRateState
    current_version_id: int | None = None
