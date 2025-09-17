from app.extensions.base_schema import BaseSchema


class DeactivateCurrentRateDetailSessionRequest(BaseSchema):
    rate_detail_id: int

class DeactivateCurrentRateDetailSessionResponse(BaseSchema):
    id: int
    rate_detail_id: int