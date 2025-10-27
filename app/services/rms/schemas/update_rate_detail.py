from app.extensions.base_schema import BaseSchema
from app.services.rms.schemas.create_rate_detail import RateDetailRateProof
from app.services.rms.schemas.rate_detail import RateDetailUpdate
from app.constants.enums.rms_enums import  RateDetailState


class UpdateRateDetailRequest(RateDetailUpdate):
    id: int
    rate_proofs: list[RateDetailRateProof] | None = None
    state: RateDetailState | None = None


class UpdateRateDetailResponse(BaseSchema):
    id: int
