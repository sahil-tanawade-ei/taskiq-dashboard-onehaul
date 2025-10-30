from app.constants.enums.rms_enums import RateDetailSessionState, RateDetailSessionSessionType
from app.extensions.base_schema import BaseSchema
from app.services.rms.schemas.rate_detail_session import RateDetailSessionRead, RateCsvProcessingCount


class GetCurrentRateDetailSessionRequest(BaseSchema):
    rate_detail_id: int
    session_type: RateDetailSessionSessionType | None = None
    charge_codes_required: bool = False


class GetCurrentRateDetailSessionResponse(RateDetailSessionRead):
    charge_codes: dict | None = None

    live_rates_stats: RateCsvProcessingCount | None = None
