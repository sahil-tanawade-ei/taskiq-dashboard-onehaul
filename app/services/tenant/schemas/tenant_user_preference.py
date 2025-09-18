from app.constants.enums.tenant_enums import (
    TenantUserPreferenceState,
    TenantUserPreferenceApplicability,
    TenantUserPreferenceTypeValue,
    TenantUserPreferenceAdminMode,
    TenantUserLogisticsMode,
    TenantUserAnalyticsMode,
)
from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_entity import TenantEntityRead


class BaseTenantUserPreference(BaseSchema):
    tenant_user_id: int
    tenant_entity_id: int | None = None
    applicability: TenantUserPreferenceApplicability = TenantUserPreferenceApplicability.NAVIGATION.value
    preference_type: TenantUserPreferenceTypeValue
    default_value: str


class TenantUserPreferenceCreate(BaseTenantUserPreference):
    state: TenantUserPreferenceState = TenantUserPreferenceState.ACTIVE
    pass


class TenantUserPreferenceRead(BaseSchema):
    tenant_entity_id: int | None = None
    preference_type: TenantUserPreferenceTypeValue | None = None
    default_value: str | None = None
    tenant_entity: TenantEntityRead | None = None

class TenantUserNavPreferenceReadSummary(BaseSchema):
        id: int

class TenantUserNavPreferenceCreate(BaseSchema):
    tenant_entity_id: int | None = None
    tenant_user_id: int | None = None
    preference_type: TenantUserPreferenceTypeValue | None = None
    state: TenantUserPreferenceState = TenantUserPreferenceState.ACTIVE
    default_value: str | None = None

class TenantUserPreferenceUpdate(TenantUserPreferenceCreate):
    id: int | None = None
    state: TenantUserPreferenceState | None = None
    tenant_user_id: int
    tenant_entity_id: int | None = None
    applicability: TenantUserPreferenceApplicability = TenantUserPreferenceApplicability.NAVIGATION.value
    preference_type: TenantUserPreferenceTypeValue
    default_value: str | None = None
