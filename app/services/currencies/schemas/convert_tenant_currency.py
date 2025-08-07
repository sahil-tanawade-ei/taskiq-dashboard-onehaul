from app.extensions.base_schema import BaseSchema


class ConvertTenantCurrencyRequest(BaseSchema):
    amount: float
    from_currency: str
    to_currency: str

class ConvertTenantCurrencyResponse(BaseSchema):
    converted_amount: float
    amount: float
    from_currency: str
    to_currency: str