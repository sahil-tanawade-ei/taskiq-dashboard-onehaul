from app.services.tenant.schemas.tenant_preference_schema import TenantPreferenceUpsert, TenantPreferenceRead


class UpsertTenantPreferenceRequest(TenantPreferenceUpsert):
    pass

class UpsertTenantPreferenceResponse(TenantPreferenceRead):
    pass