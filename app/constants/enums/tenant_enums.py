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


class TenantPreferenceState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class TenantPreferenceType(enum.Enum):
    DEFAULT_LOGIN_METHODS = "default_login_methods"
    ALLOWED_LOGIN_METHODS = "allowed_login_methods"
    TOTP_IMPLEMENTATION = "totp_implementation"


class TotoImplementation(enum.Enum):
    IS_MANDATORY = "is_mandatory"


class TenantProductSeatMappingState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class TenantUserAuthSettingState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class TenantUserAuthSettingTotpState(enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    INITIALIZED = "initialized"
    FAILED = "failed"


class TotpAppName(enum.Enum):
    ONEHAUL = "OneHaul"


class TenantUserPreferenceState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class TenantUserPreferenceApplicability(enum.Enum):
    NAVIGATION = "navigation"


class TenantUserPreferenceTypeValue(enum.Enum):
    ADMIN_CENTER = "admin_center"
    LOGISTICS = "logistics"
    ANALYTICS = "analytics"
    NAVIGATION_MODE = "navigation_mode"


class TenantUserPreferenceAdminMode(enum.Enum):
    GENERAL = "general"
    USER_MANAGEMENT = "user-management"
    ORG_MANAGEMENT = "org-management"


class TenantUserLogisticsMode(enum.Enum):
    RMS_SEA_FCL = "rms-sea-fcl-freight"
    GENERAL = "general"


class TenantUserAnalyticsMode(enum.Enum):
    GENERAL = "general"

class TenantUserRoleState(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class TenantUserRoleFunction(enum.Enum):
    SALES = "sales"
    OPERATIONS = "operations"
    FINANCE = "finance"
