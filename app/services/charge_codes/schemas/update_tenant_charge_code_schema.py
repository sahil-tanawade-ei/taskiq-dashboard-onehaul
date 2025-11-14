from app.extensions.base_schema import BaseSchema
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeUpdate


class UpdateTenantChargeCodeRequest(TenantChargeCodeUpdate):
    pass


class UpdateTenantChargeCodeResponse(BaseSchema):
    id: int
