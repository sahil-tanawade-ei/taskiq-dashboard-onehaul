from app.services.tenant.schemas.tenant_product_units_schema import (
    TenantProductUnitsRead,
    TenantProductUnitsUpdate,
)


class UpdateTenantProductUnitsRequest(TenantProductUnitsUpdate):
    pass

class UpdateTenantProductUnitsResponse(TenantProductUnitsRead):
    pass
