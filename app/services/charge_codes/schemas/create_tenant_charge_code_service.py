from app.constants.enums.charge_code_enums import TenantChargeCodeServiceState
from app.extensions.base_schema import BaseSchema
from app.services.charge_codes.schemas.tenant_charge_code_service import (
    TenantChargeCodeServiceCreate,
)


class CreateTenantChargeCodeServiceRequest(TenantChargeCodeServiceCreate):
    tenant_charge_code_id: int
    service_type: str
    service_charge_type: str
    service_charge_tag: str | None = None
    utility_charge_code_service_id: int | None = None
    default_currency: str | None = None
    transportation_mode: str | None = None
    applicability: str | None = None
    state: TenantChargeCodeServiceState = TenantChargeCodeServiceState.ACTIVE


class CreateTenantChargeCodeServiceResponse(BaseSchema):
    id: int
    state: TenantChargeCodeServiceState
