from app.constants.enums.rms_enums import RateDocumentType
from app.extensions.base_schema import BaseSchema
from app.services.rms.schemas.rate_document import RateDocumentCreate


class CreateRateDocumentRequest(RateDocumentCreate):
    pass

class CreateRateDocumentResponse(BaseSchema):
    id: int
    rate_detail_id: int
