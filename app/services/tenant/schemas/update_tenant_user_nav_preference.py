from typing import Dict

from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_user_preference import TenantUserPreferenceRead, TenantUserPreferenceCreate, \
    TenantUserNavPreferenceCreate


class UpdateTenantUserNavigationPreferenceResponse(BaseSchema):
    preferences: Dict[str, TenantUserPreferenceRead]


class UpdateTenantUserNavigationPreferenceRequest(BaseSchema):
    tenant_user_id: int
    preferences: Dict[str, TenantUserNavPreferenceCreate]

