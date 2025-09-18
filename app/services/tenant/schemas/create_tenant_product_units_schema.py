from app.services.tenant.schemas.tenant_product_units_schema import (
    TenantProductUnitsCreate,
    TenantProductUnitsRead,
)


class CreateTenantProductUnitsRequest(TenantProductUnitsCreate):
    pass


class CreateTenantProductUnitsResponse(TenantProductUnitsRead):
    pass
