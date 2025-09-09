from app.services.tenant.schemas.tenant_preference_schema import (
    TenantPreferenceRead,
    TenantPreferenceUpsert,
)


class UpsertTenantPreferenceRequest(TenantPreferenceUpsert):
    pass

class UpsertTenantPreferenceResponse(TenantPreferenceRead):
    pass