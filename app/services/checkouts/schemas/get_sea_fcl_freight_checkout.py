from app.constants.enums.rms_enums import SeaFclFreightRateMovementType
from app.extensions.base_schema import BaseSchema
from app.services.commodities.schemas.tenant_commodities import TenantCommodityReadSummary
from app.services.locations.schemas.tenant_location import TenantLocationReadSummary
from app.services.operators.schemas.tenant_operator import TenantOperatorReadSummary


class GetSeaFclFreightCheckoutRequest(BaseSchema):
    checkout_id: int


class ResponseContainer(BaseSchema):
    container_type: str
    container_size: str
    container_count: int


class GetSeaFclFreightCheckoutResponse(BaseSchema):
    origin_port: TenantLocationReadSummary
    destination_port: TenantLocationReadSummary
    containers: list[ResponseContainer]
    commodity: TenantCommodityReadSummary
    operator: TenantOperatorReadSummary
    cargo_weight: float = 0.0
    movement_type: SeaFclFreightRateMovementType | None = None
