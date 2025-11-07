from typing import Any

from app.constants.enums.rms_enums import (
    RateDetailSessionDataFormat,
    RateDetailSessionSessionType,
    RateDetailSessionState,
)
from app.extensions.base_schema import BaseSchema


class RateDetailSessionContent(BaseSchema):
    data: Any | None = None


class BaseRateDetailSession(BaseSchema):
    rate_detail_id: int
    session_type: RateDetailSessionSessionType
    data_format: RateDetailSessionDataFormat
    content: RateDetailSessionContent
    stats: dict[str, int] | None = None
    is_validated: bool | None = None


class RateDetailSessionCreate(BaseRateDetailSession):
    state: RateDetailSessionState = RateDetailSessionState.ACTIVE


class RateDetailSessionRead(BaseRateDetailSession):
    id: int
    state: RateDetailSessionState


class RateDetailSessionUpdate(BaseSchema):
    session_type: RateDetailSessionSessionType | None = None
    state: RateDetailSessionState | None = None
    data_format: RateDetailSessionDataFormat | None = None
    content: RateDetailSessionContent | None = None
    is_validated: bool | None = None
    stats: dict[str, int] | None = None


class RateDetailSessionStats(BaseSchema):
    total_records: int | None = None
    errors_count: int | None = None
    added_rates_count: int | None = None
    valid_records: int | None = None


class RateCsvProcessingCount(RateDetailSessionStats):
    processed_records: int | None = None
    total_errors_count: int | None = None
    total_auto_detections_count: int | None = None
