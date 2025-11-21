from app.extensions.base_schema import BaseSchema


class GetTenantOnefxExchangeRateRequest(BaseSchema):
    from_currency: str
    to_currency: str


class GetTenantOnefxExchangeRateResponse(BaseSchema):
    id: int
    from_currency: str
    to_currency: str
    rate: float
