from app.constants.enums.rms_enums import (
    SeaFclFreightRateMovementType,
    SeaFclFreightRateTransportationMode,
)
from app.extensions.base_schema import BaseSchema
from app.services.locations.schemas.tenant_location import TenantLocationReadSummary
from app.services.operators.schemas.tenant_operator import TenantOperatorReadSummary


class GetSeaFclFreightRateRequest(BaseSchema):
    id: int


class GetSeaFclFreightRateResponse(BaseSchema):
    id: int
    serial_id: int
    rate_detail_id: int
    movement_type: SeaFclFreightRateMovementType
    movement_via_location: TenantLocationReadSummary | None = None

    # Origin locations
    origin_location: TenantLocationReadSummary
    origin_transportation_mode_leg1: SeaFclFreightRateTransportationMode | None = None
    pol_location_id1: TenantLocationReadSummary | None = None
    origin_transportation_mode_leg2: SeaFclFreightRateTransportationMode | None = None
    pol_location_id2: TenantLocationReadSummary | None = None

    # Destination locations
    pod_location_id1: TenantLocationReadSummary | None = None
    pod_transportation_mode_leg1: SeaFclFreightRateTransportationMode | None = None
    pod_location_id2: TenantLocationReadSummary | None = None
    pod_transportation_mode_leg2: SeaFclFreightRateTransportationMode | None = None
    destination_location_id: TenantLocationReadSummary

    operator_id: TenantOperatorReadSummary
    commodity_id: int
    container_id: int
    trade_type: str
    state: str
