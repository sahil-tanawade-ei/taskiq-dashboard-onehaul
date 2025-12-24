from app.extensions.base_schema import BaseSchema
from app.services.commodities.schemas.tenant_commodities import TenantCommodityReadSummary
from app.services.locations.schemas.tenant_location import TenantLocationRead, TenantLocationReadSummary
from app.services.organization.schemas.organization import OrganizationReadSummary
from app.services.organization.schemas.organization_user import OrganizationUserReadSummary


class GetRequirementRequest(BaseSchema):
    requirement_id: int

class GetRequirementResponse(BaseSchema):
    requirement_id: int
    origin_location: TenantLocationReadSummary
    destination_location: TenantLocationReadSummary
    origin_port: TenantLocationReadSummary
    destination_port: TenantLocationReadSummary
    organization: OrganizationReadSummary
    organization_user: OrganizationUserReadSummary
    commodity: TenantCommodityReadSummary



