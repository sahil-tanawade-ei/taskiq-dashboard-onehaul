import enum


class TenantUserPreferenceState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class TenantUserPreferenceApplicability(str, enum.Enum):
    NAVIGATION = "navigation"


class TenantUserPreferenceTypeValue(str, enum.Enum):
    ADMIN_MODE = "admin_mode"
    LOGISTICS_MODE = "logistics_mode"
    ANALYTICS_MODE = "analytics_mode"
    Navigation_Mode = "navigation_mode"


class TenantUserPreferenceAdminMode(str, enum.Enum):
    GENERAL = "general"


class TenantUserLogisticsMode(str, enum.Enum):
    RMS = "rms"
    GENERAL = "general"


class TenantUserAnalyticsMode(str, enum.Enum):
    GENERAL = "general"


