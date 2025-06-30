import enum


class TenantState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    INVITED = "invited"


class TenantUserLoginMethod(enum.Enum):
    OTP = "otp"
    PASSWORD = "password"
    DEFAULT_LOGIN_METHOD = PASSWORD


class TenantUserOnboardingState(enum.Enum):
    INACTIVE = "pending"
    COMPLETED = "completed"
