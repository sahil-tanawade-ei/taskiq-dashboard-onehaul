import enum


class UserSessionState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class UserSessionAuthMode(enum.Enum):
    PASSWORD = "password"
    OAUTH = "oauth"
    SSO = "sso"
    OTP = "otp"

class UserSessionMappingState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


DEFAULT_SESSION_EXPIRES_AT = 60 * 60 * 24  # 24 hours in seconds
