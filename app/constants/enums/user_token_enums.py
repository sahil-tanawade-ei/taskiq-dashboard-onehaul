import enum


class UserTokenType(enum.Enum):
    RESET_PASSWORD = "reset_password"
    VERIFY_EMAIL = "verify_email"

class UserTokenState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    USED = "used"

