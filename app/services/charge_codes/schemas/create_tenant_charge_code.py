from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeCreate, TenantChargeCodeRead
from app.services.charge_codes.schemas.tenant_charge_code_service import TenantChargeCodeServiceCreate


class CreateTenantChargeCodeRequest(TenantChargeCodeCreate):
    oh_tenant_id: int | None = None
    charge_code_services: list[TenantChargeCodeServiceCreate] | None = None

class CreateTenantChargeCodeResponse(TenantChargeCodeRead):
    id: int