from app.services.tenant.schemas.tenant_schema import TenantCreate, TenantRead


class CreateTenantRequest(TenantCreate):
    pass


class CreateTenantResponse(TenantRead):
    pass
