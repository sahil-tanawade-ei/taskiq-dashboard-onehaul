from typing import Any

from app.constants.enums.rms_enums import RateDetailSessionDataFormat, RateDetailSessionSessionType
from app.extensions.base_schema import BaseSchema


class RateDetailSessionContent(BaseSchema):
    data: Any


class BaseRateDetailSession(BaseSchema):
    rate_detail_id: int
    session_type: RateDetailSessionSessionType
    data_format: RateDetailSessionDataFormat
    content: RateDetailSessionContent


class RateDetailSessionCreate(BaseRateDetailSession):
    pass


class RateDetailSessionRead(BaseRateDetailSession):
    id: int
