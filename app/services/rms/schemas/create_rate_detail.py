from datetime import datetime

from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import RateAdditionMode, RateDocumentType, RateSource, RateDetailSessionState
from app.extensions.base_schema import BaseSchema
from app.services.rms.schemas.create_rate_detail_session import CreateRateDetailSessionRequest


class RateDetailRateProof(BaseSchema):
    document_type: RateDocumentType
    document_url: str


class CreateRateDetailSessionInternalRequest(BaseSchema):
    stats: dict[str, int] | None = None
    content: dict | None = None
    state: RateDetailSessionState | None = None
    is_validated: bool | None = None


class CreateRateDetailRequest(BaseSchema):
    rate_addition_mode: RateAdditionMode
    organization_id: int
    organization_user_id: int
    rate_source: RateSource
    rate_source_id: str | None = None
    source_valid_from: datetime | None = None
    source_valid_to: datetime | None = None
    procured_by_user_id: int
    owning_entity_id: int | None = None
    remarks: str | None = None
    primary_service: ServiceType
    rate_proofs: list[RateDetailRateProof] | None = None
    rate_detail_session_request: CreateRateDetailSessionInternalRequest | None = None


class CreateRateDetailResponse(BaseSchema):
    id: int
    primary_service: str
    rate_detail_session_id: int | None = None
