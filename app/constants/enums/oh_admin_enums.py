import enum


class ResourceFunction(enum.Enum):
    SALES = "sales"
    SUPPLY = "supply"
    OPERATIONS = "operations"
    ACCOUNTS = "accounts"


class ResourceRoleDataScope(enum.Enum):
    SUPERADMIN = "superadmin"
    ADMIN = "admin"
    MANAGER = "manager"
    MEMBER = "member"
