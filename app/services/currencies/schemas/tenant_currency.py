from app.constants.enums.tenant_currency import TenantCurrencyState
from app.extensions.base_schema import BaseSchema


class BaseTenantCurrencySchema(BaseSchema):
    name: str
    alphabetic_code: str
    numeric_code: str
    symbol: str
    country_code: str
    minor_unit: int


class TenantCurrencyCreate(BaseTenantCurrencySchema):
    state: TenantCurrencyState = TenantCurrencyState.ACTIVE.value
    utility_currency_id: int | None = None


class TenantCurrencyRead(BaseTenantCurrencySchema):
    id: int
    state: TenantCurrencyState
    utility_currency_id: int | None = None


class ListTenantCurrencyRead(BaseTenantCurrencySchema):
    id: int
    state: TenantCurrencyState
