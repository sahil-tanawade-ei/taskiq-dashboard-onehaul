
from datetime import datetime

from utility_app.services.commodities.schemas.search_typesense_commodities import (
    CommodityGroupServicesMapped,
)

from app.constants.enums.commodity_enums import TenantCommodityGroupsState
from app.extensions.base_schema import BaseSchema


class GetCommodityGroupDetailsRequest(BaseSchema):
    id: int | None = None
    tenant_commodity_id: int | None = None

class GetCommodityGroupDetailsResponse(BaseSchema):
    id: int
    name: str
    tenant_commodity_id: int | None = None
    services_mapped: CommodityGroupServicesMapped | list[CommodityGroupServicesMapped] | None = None
    state: TenantCommodityGroupsState | None = None
    description: str | None = None
    tags: str | list[str] | None = None
    added_by_user_id: int | None = None
    created_at: datetime | None = None
    total_hs_codes: int | None = None 
    tenant_id: int | None = None
    tenant_entity_id: int | None = None

