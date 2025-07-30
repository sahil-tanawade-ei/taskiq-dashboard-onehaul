from app.constants.enums.rms_enums import RateDocumentType
from app.extensions.base_schema import BaseSchema


class CreateRateDocumentRequest(BaseSchema):
    rate_detail_id: int
    document_type: RateDocumentType
    document_url: str


class CreateRateDocumentResponse(BaseSchema):
    id: int
    rate_detail_id: int
