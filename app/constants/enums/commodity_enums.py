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
    
class TenantCommodityType(Enum):
    SECTION = "section"
    CHAPTER = "chapter"
    HEADING = "heading"
    SUB_HEADING = "sub_heading"

class TenantCommodityMappingSelectionState(Enum):
    ALL_SELECTED = "all_selected"
    PARTIALLY_SELECTED = "partially_selected"
    UNSELECTED = "unselected"
    
class TenantCommodityGroupMappingSessionType(Enum):
    CREATION = "creation"
    UPDATE = "update"
    
class TenantCommodityGroupMappingSessionState(Enum):
    INACTIVE = "inactive"
    ACTIVE = "active"
    IN_PROGRESS = "in_progress"
    FAILED = "failed"

class TenantCommodityGroupMappingSessionDataFormat(Enum):
    MANUAL = "manual"
    CSV = "csv"
