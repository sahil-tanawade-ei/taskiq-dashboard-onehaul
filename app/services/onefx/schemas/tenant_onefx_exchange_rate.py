from app.extensions.base_schema import BaseSchema


class BaseTenantOnefxExchangeRate(BaseSchema):
    from_currency: str
    to_currency: str
    rate: float
    source: str


class TenantOnefxExchangeRateCreate(BaseTenantOnefxExchangeRate):
    utility_onefx_exchange_rate_id: int


class TenantOnefxExchangeRateRead(BaseTenantOnefxExchangeRate):
    id: int
