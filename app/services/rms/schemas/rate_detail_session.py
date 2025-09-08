from app.constants.enums.rms_enums import RateDetailSessionSessionType, RateDetailSessionDataFormat
from app.extensions.base_schema import BaseSchema


class BaseRateDetailSession(BaseSchema):
    rate_detail_id: int
    session_type: RateDetailSessionSessionType
    data_format: RateDetailSessionDataFormat
    content: dict


class RateDetailSessionCreate(BaseRateDetailSession):
    pass


class RateDetailSessionRead(BaseRateDetailSession):
    id: int
