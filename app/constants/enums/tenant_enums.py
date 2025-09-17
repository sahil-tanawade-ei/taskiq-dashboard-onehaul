import enum


class TenantState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    INVITED = "invited"


class TenantLoginMethods(enum.Enum):
    OTP = "otp"
    PASSWORD = "password"
    SSO = "sso"
    DEFAULT_LOGIN_METHOD = PASSWORD


class TenantUserLoginMethods(enum.Enum):
    OTP = "otp"
    PASSWORD = "password"
    SSO = "sso"
    DEFAULT_LOGIN_METHOD = PASSWORD


class TenantUserOnboardingState(enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"


class TenantUserState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    INVITED = "invited"


class TenantEntityState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class TenantEntityUserState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class TenantUserFunctionalMappingState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class TenantAliasNames(enum.Enum):
    ENTITY = "entity"
    BRANCH = "branch"
    PRODUCT_UNIT = "product_unit"

class TenantEntityBranchState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"

class TenantProductUnitState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"

class TenantProductSeatHierarchyType(enum.Enum):
    TENANT = "tenant"
    TENANT_ENTITY = "tenant_entity"
    TENANT_ENTITY_BRANCH = "tenant_entity_branch"