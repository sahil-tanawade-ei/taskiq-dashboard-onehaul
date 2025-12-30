from app.extensions.base_schema import BaseSchema


class RemoveChargesFromCheckoutRequest(BaseSchema):
    reference_id: str
    service_charge_ids: list[int] = []


class RemoveChargesFromCheckoutResponse(BaseSchema):
    success: bool
