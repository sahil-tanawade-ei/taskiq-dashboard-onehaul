from app.extensions.base_schema import BaseSchema
from app.services.rms.schemas.rate_detail import RateDetailSummary


class CompleteSeaFclFreightRateDetailRequest(BaseSchema):
    rate_detail_id: int
    save_as_draft: bool = False

class CompleteSeaFclFreightRateDetailResponse(RateDetailSummary):
    pass
