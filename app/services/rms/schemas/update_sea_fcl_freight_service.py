from app.constants.enums.rms_enums import SeaFclFreightRateServicePaymentTerm
from app.extensions.base_schema import BaseSchema


class UpdateSeaFclFreightServiceRequest(BaseSchema):
    id: int
    payment_term: SeaFclFreightRateServicePaymentTerm | None = None
    rate_source_type: str | None = None
    rate_source_id: int | None = None


class UpdateSeaFclFreightServiceResponse(BaseSchema):
    id: int
