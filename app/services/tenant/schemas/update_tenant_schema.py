from app.services.tenant.schemas.tenant_schema import TenantRead, TenantUpdate


class UpdateTenantRequest(TenantUpdate):
    pass


class UpdateTenantResponse(TenantRead):
    pass
