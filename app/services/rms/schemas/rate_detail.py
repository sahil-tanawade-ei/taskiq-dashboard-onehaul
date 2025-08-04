from datetime import datetime

from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import RateAdditionMode, RateDetailState, RateSource
from app.extensions.base_schema import BaseSchema


class BaseRateDetail(BaseSchema):
    rate_addition_mode: RateAdditionMode
    organization_id: int
    organization_user_id: int
    rate_source: RateSource
    rate_source_id: str | None = None
    source_valid_from: datetime | None = None
    source_valid_to: datetime | None = None
    procuring_entity_id: int
    procured_by_user_id: int
    added_by_user_id: int
    owning_entity_id: int | None = None
    remarks: str | None = None
    primary_service: ServiceType
    state: str = RateDetailState.ACTIVE


class RateDetailCreate(BaseRateDetail):
    state: str = RateDetailState.ACTIVE


class RateDetailRead(RateDetailCreate):
    id: int
    state: str
