from datetime import datetime

from utility_app.constants.enums.global_enums import TradeType

from app.constants.enums.rms_enums import RateOneAssistMovementTerm, SeaFclFreightRateValidityBasis
from app.extensions.base_schema import BaseSchema
from app.services.commodities.schemas.tenant_commodities import TenantCommodityReadSummary
from app.services.containers.schemas.tenant_container import TenantContainerReadSummary
from app.services.locations.models.tenant_location import TenantLocation
from app.services.locations.schemas.tenant_location import TenantLocationReadSummary
from app.services.operators.models.tenant_operator import TenantOperator
from app.services.operators.schemas.tenant_operator import TenantOperatorReadSummary


class GetRateOneAssistDetailRequest(BaseSchema):
    rate_detail_id: int


class GetRateOneAssistDetailResponse(BaseSchema):
    rate_detail_id: int
    id: int | None = None
    trade_type: TradeType | None = None
    origin_country: TenantLocationReadSummary | None = None
    destination_country: TenantLocationReadSummary | None = None
    origin_movement_term: RateOneAssistMovementTerm | None = None
    destination_movement_term: RateOneAssistMovementTerm | None = None
    operator: TenantOperatorReadSummary | None = None
    commodity: TenantCommodityReadSummary | None = None
    container: TenantContainerReadSummary | None = None
    validity_start_date: datetime | None = None
    validity_end_date: datetime | None = None
    validity_basis: SeaFclFreightRateValidityBasis | None = None
