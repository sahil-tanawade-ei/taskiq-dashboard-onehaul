from app.extensions.base_schema import BaseSchema


class CreateSeaFCLFreightCheckoutRequest(BaseSchema):
    rate_card_id: int


class CreateSeaFclFreightCheckoutResponse(BaseSchema):
    checkout_id: int
    reference_id: str
    service_checkout_id: int
