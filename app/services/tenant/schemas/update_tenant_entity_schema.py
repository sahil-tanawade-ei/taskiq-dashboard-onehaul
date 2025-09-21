from app.services.tenant.schemas.tenant_entity import TenantEntityRead, TenantEntityUpdate


class UpdateTenantEntityRequest(TenantEntityUpdate):
    pass

class UpdateTenantEntityResponse(TenantEntityRead):
    pass

