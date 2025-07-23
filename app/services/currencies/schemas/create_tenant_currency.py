from app.extensions.base_schema import BaseSchema


class CreateTenantCurrencyRequest(BaseSchema):
    name: str
    alphabetic_code: str
    numeric_code: str
    symbol: str
    country_code: str
    minor_unit: int
    utility_currency_id: int | None = None


class CreateTenantCurrencyResponse(BaseSchema):
    id: int
    name: str
