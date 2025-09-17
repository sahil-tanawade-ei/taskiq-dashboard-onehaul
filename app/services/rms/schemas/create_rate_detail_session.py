from app.services.rms.schemas.rate_detail_session import (
    RateDetailSessionCreate,
    RateDetailSessionRead,
)


class CreateRateDetailSessionRequest(RateDetailSessionCreate):
    pass


class CreateRateDetailSessionResponse(RateDetailSessionRead):
    pass
