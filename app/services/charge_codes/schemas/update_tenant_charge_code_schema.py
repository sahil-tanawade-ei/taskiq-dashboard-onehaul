from app.extensions.base_schema import BaseSchema
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeUpdate
from app.services.charge_codes.schemas.tenant_charge_code_service import (
    TenantChargeCodeServiceUpdate,
)


class TenantChargeCodeServiceCreateOrUpdate(TenantChargeCodeServiceUpdate):
    id: int | None = None

class UpdateTenantChargeCodeRequest(TenantChargeCodeUpdate):
    services: list[TenantChargeCodeServiceCreateOrUpdate] | None = None
    oh_tenant_id: int | None = None


class UpdateTenantChargeCodeResponse(BaseSchema):
    id: int
