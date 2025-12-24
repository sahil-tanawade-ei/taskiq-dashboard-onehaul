
from app.extensions.base_schema import BaseSchema
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeRead
from app.services.charge_codes.schemas.tenant_charge_code_service import (
    TenantChargeCodeServiceSummaryRead,
)
from app.services.currencies.schemas.tenant_currency import TenantCurrencyRead
from app.services.tenant.schemas.tenant_entity import TenantEntityRead
from app.services.users.schemas.user_schema import UserReadSummary


class GetTenantChargeCodeRequest(BaseSchema):
    id: int


class GetTenantChargeCodeResponse(TenantChargeCodeRead):
    tenant_entities: list[TenantEntityRead] | None = None
    services: list[TenantChargeCodeServiceSummaryRead] | None = None
    created_by: UserReadSummary | None = None
    default_currency_data: TenantCurrencyRead | None = None
    charge_unit_calculation: str | None = None


