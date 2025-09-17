from app.services.rms.schemas.rate_detail_session import (
    RateDetailSessionRead,
    RateDetailSessionUpdate,
)


class UpdateRateDetailSessionRequest(RateDetailSessionUpdate):
    id: int


class UpdateRateDetailSessionResponse(RateDetailSessionRead):
    pass
