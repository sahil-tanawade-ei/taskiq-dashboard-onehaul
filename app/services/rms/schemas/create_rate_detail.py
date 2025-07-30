from datetime import datetime

from app.constants.enums.rms_enums import RateAdditionMode, RateSource, RateDocumentType
from app.extensions.base_schema import BaseSchema
from utility_app.constants.enums.global_enums import ServiceType

from app.services.rms.schemas.create_rate_document import CreateRateDocumentRequest


class RateDetailRateProof(BaseSchema):
    document_type: RateDocumentType
    document_url: str


class CreateRateDetailRequest(BaseSchema):
    rate_addition_mode: RateAdditionMode
    organization_id: int
    organization_user_id: int
    rate_source: RateSource
    rate_source_id: str
    source_valid_from: datetime | None = None
    source_valid_to: datetime | None = None
    procuring_entity_id: int
    procured_by_user_id: int
    owning_entity_id: int | None = None
    remarks: str | None = None
    primary_service: ServiceType
    rate_proofs: list[RateDetailRateProof] | None = None


class CreateRateDetailResponse(BaseSchema):
    id: int
    primary_service: str
