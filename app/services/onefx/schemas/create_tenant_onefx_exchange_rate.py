from app.extensions.base_schema import BaseSchema
from app.services.onefx.schemas.tenant_onefx_exchange_rate import TenantOnefxExchangeRateCreate


class CreateTenantOnefxExchangeRateRequest(TenantOnefxExchangeRateCreate):
    pass


class CreateTenantOnefxExchangeRateResponse(BaseSchema):
    id: int
