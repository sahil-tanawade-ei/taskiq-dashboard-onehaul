from pydantic import Field
from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability
from utility_app.constants.enums.global_enums import ServiceType

from app.extensions.base_schema import BaseSchema
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeSummaryRead


class GetServiceMandatoryChargesRequest(BaseSchema):
    service_type: ServiceType
    applied_at: list[ChargeCodeApplicability] = Field(default_factory=list)

class GetServiceMandatoryChargesResponse(BaseSchema):
    charges: list[TenantChargeCodeSummaryRead]