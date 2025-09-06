import enum


class TenantUserAuthSettingState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class TenantUserAuthSettingTotpState(enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    INITIALIZED = "initialized"
    FAILED = "failed"

class TotpAppName(enum.Enum):
    EAGLEINBRIT = "eagleinbrit"
