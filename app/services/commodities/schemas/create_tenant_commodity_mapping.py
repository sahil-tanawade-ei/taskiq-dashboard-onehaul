from __future__ import annotations
from typing import Any
from pydantic import Field, model_validator
from app.extensions.base_schema import BaseSchema
from app.constants.enums.commodity_enums import TenantCommodityMappingSelectionState, TenantCommodityGroupsState, TenantCommodityType


class CommodityNode(BaseSchema):
    all_selected_ids: list[int] | None = None 
    partial_selected_ids: list[int] | None = None 
    
class CreateTenantCommodityMappingRequest(BaseSchema):
    session_id: int | None = None
    commodity_group_id: int
    mappings: dict[TenantCommodityType, CommodityNode]

class CreateTenantCommodityMappingRead(BaseSchema):
    tenant_commodity_group_id: int
    parent_tenant_commodity_id: int
    child_tenant_commodity_id: int
    state: TenantCommodityGroupsState | None = TenantCommodityGroupsState.ACTIVE
    
class CreateTenantCommodityMapping(BaseSchema):
    data: list[CreateTenantCommodityMappingRead] | None = []

class CreateTenantCommodityMappingResponse(BaseSchema):
    created_count: int = 0
    skipped_count: int = 0
