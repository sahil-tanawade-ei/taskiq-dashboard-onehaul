from app.constants.enums.charge_code_enums import TenantChargeCodeServiceState
from app.extensions.base_schema import BaseSchema


class BaseTenantChargeCodeService(BaseSchema):
    tenant_charge_code_id: int
    service_type: str
    service_type: str
    service_charge_type: str
    service_charge_tag: str | None = None
    utility_charge_code_service_id: int | None = None
    is_mandatory: bool | None = None
    is_default_service_charge: bool | None = None


class TenantChargeCodeServiceCreate(BaseTenantChargeCodeService):
    state: TenantChargeCodeServiceState = TenantChargeCodeServiceState.ACTIVE.value


class TenantChargeCodeServiceRead(BaseTenantChargeCodeService):
    id: int
    state: TenantChargeCodeServiceState
