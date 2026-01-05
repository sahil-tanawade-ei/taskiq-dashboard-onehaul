from pydantic import Field

from app.extensions.base_schema import BaseSchema
from app.services.commodities.schemas.tenant_commodities import TenantCommodityReadSummary
from app.services.locations.schemas.tenant_location import TenantLocationRead, TenantLocationReadSummary
from app.services.searches.schemas.search_schema import SearchReadWithOrganizationDetails
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_requirement_schema import \
    SearchSeaFclFreightRequirementReadSummary


class GetRequirementRequest(BaseSchema):
    requirement_id: int


class GetRequirementResponse(SearchSeaFclFreightRequirementReadSummary):
    origin_location: TenantLocationReadSummary
    origin_leg1_location: TenantLocationReadSummary | None = None
    origin_main_port: TenantLocationReadSummary
    destination_main_port: TenantLocationReadSummary
    destination_leg1_location: TenantLocationReadSummary | None = None
    destination_location: TenantLocationReadSummary
    search_details: SearchReadWithOrganizationDetails = Field(..., alias='search')
    commodity: TenantCommodityReadSummary
