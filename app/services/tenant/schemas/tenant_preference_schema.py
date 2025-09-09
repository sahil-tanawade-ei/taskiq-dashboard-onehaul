from typing import Any

from app.constants.enums.tenant_preference_enums import TenantPreferenceState, TenantPreferenceType
from app.extensions.base_schema import BaseSchema


class TenantPreferenceBaseSchema(BaseSchema):
    tenant_id: int
    preference_type: TenantPreferenceType
    data: dict[str, Any]

class TenantPreferenceUpdate(TenantPreferenceBaseSchema):
    id: int
    state: TenantPreferenceState | None = None

class TenantPreferenceUpsert(TenantPreferenceBaseSchema):
    id: int | None = None
    state: TenantPreferenceState = TenantPreferenceState.ACTIVE


class TenantPreferenceRead(TenantPreferenceBaseSchema):
    state: TenantPreferenceState
