from __future__ import annotations
from typing import Any
from pydantic import Field, model_validator
from app.extensions.base_schema import BaseSchema
from app.constants.enums.commodity_enums import TenantCommodityMappingSelectionState, TenantCommodityGroupsState


class CommodityNode(BaseSchema):
    all_selected: bool = False
    type: str | None = ""
    included_ids: dict[str, "CommodityNode"] | None = {}
    excluded_ids: dict[str, "CommodityNode"] | None = {}
    state: TenantCommodityMappingSelectionState | None =  TenantCommodityMappingSelectionState.UNSELECTED.value


class CreateTenantCommodityMappingRequest(BaseSchema):
    commodity_group_id: int
    mappings: dict[str, CommodityNode]

class CreateTenantCommodityMappingRead(BaseSchema):
    tenant_commodity_group_id: int
    child_tenant_commodity_id: int
    state: TenantCommodityGroupsState | None = TenantCommodityGroupsState.ACTIVE
    display_state: TenantCommodityMappingSelectionState
    
class CreateTenantCommodityMapping(BaseSchema):
    data: list[CreateTenantCommodityMappingRead] | None = []

class CreateTenantCommodityMappingResponse(BaseSchema):
    created_count: int = 0
    skipped_count: int = 0
