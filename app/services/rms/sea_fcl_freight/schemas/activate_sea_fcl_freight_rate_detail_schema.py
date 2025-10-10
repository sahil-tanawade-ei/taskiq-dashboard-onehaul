from app.extensions.base_schema import BaseSchema
from app.services.rms.schemas.rate_detail import RateDetailSummary

class ActivateSeaFclFreightRateDetailRequest(BaseSchema):
    id: int
    save_as_draft: bool = False

class ActivateSeaFclFreightRateDetailResponse(RateDetailSummary):
    pass
