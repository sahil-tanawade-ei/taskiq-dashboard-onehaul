from datetime import datetime

from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import RateAdditionMode, RateDetailState, RateSource
from app.extensions.base_schema import BaseSchema
from app.services.users.schemas.user_schema import UserReadSummary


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


class RateDetailCreate(BaseRateDetail):
    state: str = RateDetailState.DRAFT


class RateDetailRead(BaseRateDetail):
    id: int
    state: str
    created_at: datetime | None = None


class RateDetailReadSummary(BaseSchema):
    id: int
    added_by_user: UserReadSummary | None = None
    rate_addition_mode: RateAdditionMode | None = None

class RateDetailUpdate(BaseSchema):
    rate_addition_mode: RateAdditionMode | None = None
    organization_id: int | None = None
    organization_user_id: int | None = None
    rate_source: RateSource | None = None
    rate_source_id: str | None = None
    source_valid_from: datetime | None = None
    source_valid_to: datetime | None = None
    procuring_entity_id: int | None = None
    procured_by_user_id: int | None = None
    remarks: str | None = None
    primary_service: ServiceType | None = None
    state: RateDetailState | None = None


class RateDetailSummary(BaseSchema):
    source_valid_from: datetime | None = None
    source_valid_to: datetime | None = None
    rate_source: RateSource | None = None
    state: str | None = None
