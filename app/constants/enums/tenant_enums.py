import enum


class TenantState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    INVITED = "invited"


class TenantUserLoginMethods(enum.Enum):
    OTP = "otp"
    PASSWORD = "password"
    DEFAULT_LOGIN_METHOD = PASSWORD


class TenantLoginMethods(enum.Enum):
    OTP = "otp"
    PASSWORD = "password"
    DEFAULT_LOGIN_METHOD = PASSWORD


class TenantUserOnboardingState(enum.Enum):
    INACTIVE = "pending"
    COMPLETED = "completed"


class TenantUserState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    INVITED = "invited"

class TenantUserPlatformModes(enum.Enum):
    ADMIN_CENTER = "admin_center"
    LOGISTICS = "logistics"
    ANALYTICS = "analytics"
