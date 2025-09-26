
from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_user_preference import (
    TenantUserNavPreferenceCreate,
)


class UpdateTenantUserNavigationPreferenceResponse(BaseSchema):
    message: str | None = None


class UpdateTenantUserNavigationPreferenceRequest(BaseSchema):
    tenant_user_id: int | None = None
    preferences: dict[str, TenantUserNavPreferenceCreate]
    session_id: str | None = None
    user_id: int | None = None
    invalidate_user_session_cache: bool = False

