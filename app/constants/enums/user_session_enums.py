import enum


class UserSessionState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"

class MaxAllowedActiveSessions(enum.Enum):
    DEFAULT_LIMIT = 1000

class UserSessionAuthMode(enum.Enum):
    PASSWORD = "password"
    OAUTH = "oauth"
    SSO = "sso"
    OTP = "otp"


class UserSessionMappingState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"

class UserSessionDeviceType(enum.Enum):
    DESKTOP = "desktop"
    MOBILE = "mobile"
    TABLET = "tablet"
    OTHER = "other"

class ApiConfigConstants(enum.Enum):
    SKIP_TOTOP_AUTHENTICATION = 'skip_totp_authentication'

DEFAULT_SESSION_EXPIRES_AT = 3600 * 24  # Default session expiration time in seconds (24 hours)
