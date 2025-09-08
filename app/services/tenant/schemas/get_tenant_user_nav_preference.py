
from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_user_preference import (
    TenantUserPreferenceRead,
)


class GetTenantUserNavPreferenceResponse(BaseSchema):
    preferences: dict[str, TenantUserPreferenceRead]
    preference_keys: dict[str, str] | None = None

class GetTenantUserNavPreferenceRequest(BaseSchema):
    tenant_user_id: int
    tenant_entity_id: int | None = None
    include_entity: bool = False

