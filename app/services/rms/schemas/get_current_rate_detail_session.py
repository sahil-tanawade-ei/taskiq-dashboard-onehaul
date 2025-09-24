from app.constants.enums.rms_enums import RateDetailSessionState, RateDetailSessionSessionType
from app.extensions.base_schema import BaseSchema
from app.services.rms.schemas.rate_detail_session import RateDetailSessionRead


class GetCurrentRateDetailSessionRequest(BaseSchema):
    rate_detail_id: int
    session_type: RateDetailSessionSessionType | None = None



class GetCurrentRateDetailSessionResponse(RateDetailSessionRead):
    pass
