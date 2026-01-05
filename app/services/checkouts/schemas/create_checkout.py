from utility_app.constants.enums.global_enums import ServiceType

from app.extensions.base_schema import BaseSchema


class CreateCheckoutRequest(BaseSchema):
    rate_card_id: int
    primary_service: ServiceType


class CreateCheckoutResponse(BaseSchema):
    checkout_id: int
    reference_id: str
    service_checkout_id: int
