from app.constants.enums.charge_code_enums import TenantChargeCodeServiceState
from app.extensions.base_schema import BaseSchema
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeRead


class BaseTenantChargeCodeService(BaseSchema):
    tenant_charge_code_id: int
    service_type: str
    service_charge_type: str
    service_charge_tag: str | None = None
    utility_charge_code_service_id: int | None = None
    is_mandatory: bool | None = None
    is_default_service_charge: bool | None = None
    utility_charge_code_id: int | None = None
    default_currency: str | None = None
    transportation_mode: str | None = None
    applicable_at: str | None = None

class TenantChargeCodeServiceCreate(BaseTenantChargeCodeService):
    state: TenantChargeCodeServiceState = TenantChargeCodeServiceState.ACTIVE


class TenantChargeCodeServiceRead(BaseTenantChargeCodeService):
    id: int
    state: TenantChargeCodeServiceState

class TenantChargeCodeServiceSummaryRead(BaseSchema):
    id: int
    tenant_charge_code_id: int
    service_type: str
    service_charge_type: str
    is_mandatory: bool | None = None


class TenantChargeCodeServiceWithChargeRead(TenantChargeCodeServiceRead):
    tenant_charge_code: TenantChargeCodeRead
