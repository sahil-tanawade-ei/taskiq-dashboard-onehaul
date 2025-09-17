from app.services.tenant.schemas.tenant_product_units_schema import (
    TenantProductUnitsUpdate,
    TenantProductUnitsRead,
)


class UpdateTenantProductUnitsRequest(TenantProductUnitsUpdate):
    pass

class UpdateTenantProductUnitsResponse(TenantProductUnitsRead):
    pass
