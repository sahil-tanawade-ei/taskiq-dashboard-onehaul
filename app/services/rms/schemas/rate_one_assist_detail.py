from datetime import datetime

from utility_app.constants.enums.global_enums import TradeType

from app.constants.enums.rms_enums import RateOneAssistMovementTerm, SeaFclFreightRateValidityBasis
from app.extensions.base_schema import BaseSchema


class BaseRateOneAssistDetail(BaseSchema):
    rate_detail_id: int
    trade_type: TradeType | None = None
    origin_country_id: int | None = None
    destination_country_id: int | None = None
    origin_movement_term: RateOneAssistMovementTerm | None = None
    destination_movement_term: RateOneAssistMovementTerm | None = None
    operator_id: int | None = None
    commodity_id: int | None = None
    container_id: int | None = None
    validity_start_date: datetime | None = None
    validity_end_date: datetime | None = None
    validity_basis: SeaFclFreightRateValidityBasis | None = None
    origin_location_type: str | None = None
    destination_location_type: str | None = None


class RateOneAssistDetailCreate(BaseRateOneAssistDetail):
    pass

class RateOneAssistDetailRead(BaseRateOneAssistDetail):
    id: int

class RateOneAssistDetailUpdate(BaseRateOneAssistDetail):
    id: int
