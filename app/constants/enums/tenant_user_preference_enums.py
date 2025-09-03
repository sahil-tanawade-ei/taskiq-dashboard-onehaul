import enum

from app.constants.enums.global_enums import PlatformModes


class TenantUserPreferenceState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class TenantUserPreferenceApplicability(enum.Enum):
    NAVIGATION = "navigation"


class TenantUserPreferenceTypeValue( enum.Enum):
    ADMIN_CENTER = "admin_center"
    LOGISTICS = "logistics"
    ANALYTICS = "analytics"
    Navigation_Mode = "navigation_mode"

class TenantUserPreferenceAdminMode(enum.Enum):
    GENERAL = "general"


class TenantUserLogisticsMode(enum.Enum):
    RMS = "rms"
    GENERAL = "general"


class TenantUserAnalyticsMode(enum.Enum):
    GENERAL = "general"


