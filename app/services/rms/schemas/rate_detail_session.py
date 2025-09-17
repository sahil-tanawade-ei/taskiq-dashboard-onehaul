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
    state: RateDetailSessionState | None = None
    data_format: RateDetailSessionDataFormat
    content: RateDetailSessionContent


class RateDetailSessionCreate(BaseRateDetailSession):
    pass


class RateDetailSessionRead(BaseRateDetailSession):
    id: int


class RateDetailSessionUpdate(BaseSchema):
    session_type: RateDetailSessionSessionType | None = None
    state: RateDetailSessionState | None = None
    data_format: RateDetailSessionDataFormat | None = None
    content: RateDetailSessionContent | None = None
