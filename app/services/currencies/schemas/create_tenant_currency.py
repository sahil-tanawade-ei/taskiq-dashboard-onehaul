from app.extensions.base_schema import BaseSchema
from app.services.currencies.schemas.tenant_currency import TenantCurrencyCreate


class CreateTenantCurrencyRequest(TenantCurrencyCreate):
    pass


class CreateTenantCurrencyResponse(BaseSchema):
    id: int
    name: str
