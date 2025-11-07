from enum import Enum


class TenantCommodityState(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"

class TenantCommodityGroupsState(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    DRAFT = "draft"

class TenantCommodityMappingDisplayState(Enum):
    UNSELECTED = 0
    SELECTED = 1
    PARTIALLY_SELECTED = 2

