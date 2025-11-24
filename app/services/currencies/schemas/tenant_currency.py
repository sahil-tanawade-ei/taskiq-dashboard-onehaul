from app.constants.enums.currency_enums import TenantCurrencyState
from app.extensions.base_schema import BaseSchema


class BaseTenantCurrencySchema(BaseSchema):
    name: str
    alphabetic_code: str | None = None
    numeric_code: str | None = None
    symbol: str | None = None
    minor_unit: int | None = None
    entity: str | None = None
    fractional_unit: str | None = None
    number_to_basic: int | None = None
    country_code_alpha_2: str | None = None
    state: str = TenantCurrencyState.ACTIVE
    entity_flag: str | None = None
    other_entity_code:  list[str] | None = None
    central_bank: str | None = None
    utility_currency_id: int | list[int] | None = None


class TenantCurrencyCreate(BaseTenantCurrencySchema):
    state: TenantCurrencyState = TenantCurrencyState.ACTIVE
    utility_currency_id: int | None = None


class TenantCurrencyRead(BaseTenantCurrencySchema):
    id: int
    state: TenantCurrencyState

class ListTenantCurrencyRead(BaseTenantCurrencySchema):
    id: int
    state: TenantCurrencyState


