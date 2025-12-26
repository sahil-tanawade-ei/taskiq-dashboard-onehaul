from utility_app.services.commodities.schemas.search_typesense_commodities import (
    CommodityGroupServicesMapped,
)

from app.constants.enums.commodity_enums import TenantCommodityGroupsState
from app.extensions.base_schema import BaseSchema


class UpdateCommodityGroupDetailRequestDto(BaseSchema):
    id: int
    name: str | None = None
    services_mapped: CommodityGroupServicesMapped | list[CommodityGroupServicesMapped] | None = None
    description: str | None = None
    tags: str | list[str] | None = None
    state: str | None = TenantCommodityGroupsState.ACTIVE.value

class UpdateCommodityGroupDetailResponseDto(BaseSchema):
    id: int
    name: str
    message: str | None = "Commodity Group Detail modified successfully"