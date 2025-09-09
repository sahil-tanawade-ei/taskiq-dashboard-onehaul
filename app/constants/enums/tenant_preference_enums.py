import enum


class TenantPreferenceState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class TenantPreferenceType(enum.Enum):
    DEFAULT_LOGIN_METHODS = "default_login_methods"
    ALLOWED_LOGIN_METHODS = "allowed_login_methods"
    TOTP_IMPLEMENTATION = "totp_implementation"

class TotoImplementation(enum.Enum):
    IS_MANDATORY = "is_mandatory"