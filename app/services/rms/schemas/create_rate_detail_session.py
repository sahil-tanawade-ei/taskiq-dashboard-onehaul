from app.services.rms.schemas.rate_detail_session import BaseRateDetailSession


class CreateRateDetailSessionRequest(BaseRateDetailSession):
    pass


class CreateRateDetailSessionResponse(BaseRateDetailSession):
    id: int
