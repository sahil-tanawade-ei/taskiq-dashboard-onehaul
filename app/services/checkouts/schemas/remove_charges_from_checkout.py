from app.extensions.base_schema import BaseSchema


class RemoveChargesFromCheckoutRequest(BaseSchema):
    checkout_id: int
    service_charge_ids: list[int] = []


class RemoveChargesFromCheckoutResponse(BaseSchema):
    success: bool
