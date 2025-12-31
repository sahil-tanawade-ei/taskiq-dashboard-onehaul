from app.extensions.base_schema import BaseSchema


class RequestServiceCharge(BaseSchema):
    service_type: str
    service_id: int
    charge_code: str
    includes_charge_codes: list[str] = []
    currency: str
    unit: str
    price: float


class AddChargesToCheckoutRequest(BaseSchema):
    reference_id: str
    charges: list[RequestServiceCharge]


class AddChargesToCheckoutResponse(BaseSchema):
    success: bool
    message: str | None = None
