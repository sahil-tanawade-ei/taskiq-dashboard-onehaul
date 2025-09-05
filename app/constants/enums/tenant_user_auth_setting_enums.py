import enum

class TenantUserAuthSettingState(enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    INITIALIZED = "initialized"
    FAILED = "failed"
