
from app.constants.enums.tenant_enums import TenantUserOnboardingState
from app.extensions.base_schema import BaseSchema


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
