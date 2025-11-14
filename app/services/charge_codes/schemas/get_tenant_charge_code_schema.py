from app.extensions.base_schema import BaseSchema
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeRead
from app.services.charge_codes.schemas.tenant_charge_code_service import TenantChargeCodeServiceSummaryRead
from app.services.tenant.schemas.tenant_entity import TenantEntityRead


class GetTenantChargeCodeRequest(BaseSchema):
    id: int


class GetTenantChargeCodeResponse(TenantChargeCodeRead):
    tenant_entities: list[TenantEntityRead] | None = None
    services: list[TenantChargeCodeServiceSummaryRead] | None = None
