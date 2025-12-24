from app.constants.enums.tenant_enums import TenantUserOnboardingState
from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_entity import TenantEntityRead
from app.services.users.schemas.user_schema import UserRead, UserReadSummary


class BaseTenantUser(BaseSchema):
    user_id: int
    tenant_id: int
    employment_entity_id: int
    is_exclusive: bool = False
    reporting_manager_id: int | None = None


class TenantUserCreate(BaseSchema):
    user_id: int
    tenant_id: int
    employment_entity_id: int
    is_exclusive: bool = False
    reporting_manager_id: int | None = None
    onboarding_state: str = TenantUserOnboardingState.PENDING
    exclusive_entity_id: int | None = None
    allowed_login_methods: list[str] | None = None
    allowed_platform_modes: list[str] | None = None


class TenantUserReadSummary(BaseTenantUser):
    id: int
    onboarding_state: TenantUserOnboardingState


class TenantUserReadSummaryWithUser(BaseTenantUser):
    id: int
    onboarding_state: TenantUserOnboardingState
    employment_entity: TenantEntityRead | None = None
    user: UserRead | None = None
    is_totp_mandatory: bool | None = None
    is_totp_exempted: bool | None = None


class TenantUserRead(BaseSchema):
    id: int
    user_id: int
    tenant_id: int
    user: UserRead | None = None
