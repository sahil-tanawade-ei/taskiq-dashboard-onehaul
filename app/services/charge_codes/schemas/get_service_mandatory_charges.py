from pydantic import Field
from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability
from utility_app.constants.enums.global_enums import ServiceType

from app.extensions.base_schema import BaseSchema
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeSummaryRead


class ServiceMandatoryChargesRequest(BaseSchema):
    service_type: ServiceType
    applicability: ChargeCodeApplicability
    transportation_leg: str | None = None


class GetServiceMandatoryChargesRequest(BaseSchema):
    data: list[ServiceMandatoryChargesRequest] = Field(default_factory=list)
    tenant_entity_ids: int |  list[int] | None = None



class ServiceMandatoryChargesResponse(BaseSchema):
    service_type: ServiceType
    applicability: ChargeCodeApplicability
    charges: list[TenantChargeCodeSummaryRead]
    transportation_leg: str | None = None


class GetServiceMandatoryChargesResponse(BaseSchema):
    data: list[ServiceMandatoryChargesResponse]
