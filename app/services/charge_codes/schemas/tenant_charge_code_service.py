from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability, ServiceChargeType
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.charge_code_enums import TenantChargeCodeServiceState
from app.extensions.base_schema import BaseSchema
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeRead


class BaseTenantChargeCodeService(BaseSchema):
    tenant_charge_code_id: int
    service_type: ServiceType
    service_charge_type: ServiceChargeType | None = None
    utility_charge_code_service_id: int | None = None
    is_mandatory: bool | None = None
    utility_charge_code_id: int | None = None
    applicability: ChargeCodeApplicability | None = ChargeCodeApplicability.BOTH
    is_default: bool | None = None


class TenantChargeCodeServiceCreate(BaseTenantChargeCodeService):
    tenant_charge_code_id: int | None = None
    state: TenantChargeCodeServiceState = TenantChargeCodeServiceState.ACTIVE


class TenantChargeCodeServiceRead(BaseTenantChargeCodeService):
    id: int
    state: TenantChargeCodeServiceState


class TenantChargeCodeServiceUpdate(BaseSchema):
    id: int
    service_type: ServiceType | None = None
    service_charge_type: ServiceChargeType | None = None
    utility_charge_code_service_id: int | None = None
    is_mandatory: bool | None = None
    state: TenantChargeCodeServiceState | None = None
    applicability: ChargeCodeApplicability | None = None


class TenantChargeCodeServiceSummaryRead(BaseSchema):
    id: int
    tenant_charge_code_id: int
    service_type: str
    service_charge_type: str | None = None
    is_mandatory: bool | None = None
    applicability: ChargeCodeApplicability | None = None
    state: TenantChargeCodeServiceState


class TenantChargeCodeServiceWithChargeRead(TenantChargeCodeServiceRead):
    tenant_charge_code: TenantChargeCodeRead
