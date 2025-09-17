from app.services.rms.schemas.rate_detail_session import RateDetailSessionUpdate, RateDetailSessionRead


class UpdateRateDetailSessionRequest(RateDetailSessionUpdate):
    id: int


class UpdateRateDetailSessionResponse(RateDetailSessionRead):
    pass
