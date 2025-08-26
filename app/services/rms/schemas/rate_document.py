from app.constants.enums.rms_enums import RateDocumentState, RateDocumentType
from app.extensions.base_schema import BaseSchema


class BaseRateDocument(BaseSchema):
    rate_detail_id: int
    document_type: RateDocumentType
    document_url: str
    sea_fcl_freight_rate_id: int | None = None


class RateDocumentCreate(BaseRateDocument):
    state: RateDocumentState = RateDocumentState.ACTIVE


class RateDocumentRead(BaseRateDocument):
    id: int
    state: RateDocumentState


class RateDocumentSummary(BaseSchema):
    id: int
    document_type: RateDocumentType
    document_url: str
