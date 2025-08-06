from app.extensions.base_schema import BaseSchema
from app.services.rms.schemas.rate_detail import RateDetailUpdate


class UpdateRateDetailRequest(RateDetailUpdate):
    id: int


class UpdateRateDetailResponse(BaseSchema):
    id: int
