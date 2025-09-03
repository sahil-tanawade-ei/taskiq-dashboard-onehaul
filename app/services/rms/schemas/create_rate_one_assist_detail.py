from app.extensions.base_schema import BaseSchema
from app.services.rms.schemas.rate_one_assist_detail import RateOneAssistDetailCreate


class CreateRateOneAssistDetailRequest(RateOneAssistDetailCreate):
    pass


class CreateRateOneAssistDetailResponse(BaseSchema):
    id: int
    rate_detail_id: int
