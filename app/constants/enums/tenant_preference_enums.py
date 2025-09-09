import enum


class TenantPreferenceState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class TenantPreferenceType(enum.Enum):
    DEFAULT_LOGIN_METHODS = "default_login_methods"
    ALLOW_LOGIN_METHODS = "allow_login_methods"
    TOTP_IMPLEMENTATION = "totp_implementation"