from utility_app.services.commodities.schemas.search_typesense_commodities import (
    CommodityGroupServicesMapped,
)

from app.constants.enums.commodity_enums import TenantCommodityGroupsState
from app.extensions.base_schema import BaseSchema


class CreateCommodityGroupDetailRequestDto(BaseSchema):
    name: str
    services_mapped: CommodityGroupServicesMapped | list[CommodityGroupServicesMapped] | None = None
    description: str | None = None
    tags: str | list[str] | None = None
    added_by_user_id: int | None = None
    tenant_entity_id: int | None = None
    
class CreateCommodityGroupDetailRead(CreateCommodityGroupDetailRequestDto):
    id: int | None = None
    state: TenantCommodityGroupsState | None = None

class CreateCommodityGroupDetailResponseDto(BaseSchema):
    id: int
    name: str
    message: str | None = "Commodity Group Detail created successfully"