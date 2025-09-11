from app.services.tenant.schemas.tenant_entity import TenantEntityUpdate, TenantEntityRead

class UpdateTenantEntityRequest(TenantEntityUpdate):
    pass

class UpdateTenantEntityResponse(TenantEntityRead):
    pass

