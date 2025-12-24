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

class MaxPageLimit(enum.IntEnum):
    DEFAULT = 20
    SMALL = 100
    MAX_TYPESENSE_LIMIT = 250
    MEDIUM = 500
    LARGE = 1000
    MAX = 10000

