from typing import Any

from app.constants.enums.commodity_enums import (
    TenantCommodityGroupMappingSessionDataFormat,
    TenantCommodityGroupMappingSessionState,
    TenantCommodityGroupMappingSessionType,
)
from app.extensions.base_schema import BaseSchema


class CommodityGroupSessionContent(BaseSchema):
    data: Any | None = None


class BaseCommodityGroupSession(BaseSchema):
    commodity_group_id: int
    session_type: TenantCommodityGroupMappingSessionType
    data_format: TenantCommodityGroupMappingSessionDataFormat
    content: CommodityGroupSessionContent


class CommodityGroupSessionCreate(BaseCommodityGroupSession):
    state: TenantCommodityGroupMappingSessionState = TenantCommodityGroupMappingSessionState.ACTIVE


class CommodityGroupSessionRead(BaseCommodityGroupSession):
    id: int
    state: TenantCommodityGroupMappingSessionState


class CommodityGroupSessionUpdate(BaseSchema):
    session_type: TenantCommodityGroupMappingSessionType | None = None
    state: TenantCommodityGroupMappingSessionState | None = None
    data_format: TenantCommodityGroupMappingSessionDataFormat | None = None
    content: CommodityGroupSessionContent | None = None
