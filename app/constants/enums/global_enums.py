import enum


class Platform(enum.Enum):
    APP = "app"
    ADMIN = "admin"
    TENANT = "tenant"


class PlatformModes(enum.Enum):
    ADMIN_CENTER = "admin_center"
    LOGISTICS = "logistics"
    ANALYTICS = "analytics"

class NovuWorkflows(enum.Enum):
    EMAIL_VERIFICATION_CODE = "email-verification-code"
