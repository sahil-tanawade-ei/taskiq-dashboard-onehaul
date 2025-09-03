from typing import Dict

from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_user_preference import TenantUserPreferenceRead, TenantUserPreferenceUpdate



class GetTenantUserNavPreferenceResponse(BaseSchema):
    preferences: Dict[str, TenantUserPreferenceRead]


class GetTenantUserNavPreferenceRequest(BaseSchema):
    tenant_user_id: int
    tenant_entity_id: int | None = None
    include_entity: bool = False

