from app.services.tenant.schemas.tenant_preference_schema import (
    TenantPreferenceRead,
    TenantPreferenceUpsert,
)


class UpsertTenantPreferenceRequest(TenantPreferenceUpsert):
    tenant_id: int | None = None
    pass


class UpsertTenantPreferenceResponse(TenantPreferenceRead):
    pass
