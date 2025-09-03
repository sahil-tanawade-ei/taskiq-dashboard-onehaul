from datetime import datetime
from email.policy import default

from pydantic import Field
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import RateAdditionMode, RateDocumentType, RateSource
from app.extensions.base_schema import BaseSchema
from app.services.rms.schemas.create_rate_one_assist_detail import CreateRateOneAssistDetailRequest


class RateDetailRateProof(BaseSchema):
    document_type: RateDocumentType
    document_url: str


class RequestRateOneAssistDetail(CreateRateOneAssistDetailRequest):
    rate_detail_id: int = Field(default=None, exclude=True)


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
    rate_one_assist_detail: RequestRateOneAssistDetail | None = None


class CreateRateDetailResponse(BaseSchema):
    id: int
    primary_service: str
