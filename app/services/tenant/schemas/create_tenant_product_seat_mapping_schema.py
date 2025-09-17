from app.services.tenant.schemas.tenant_product_seat_mapping_schema import (
    TenantProductSeatMappingCreate,
    TenantProductSeatMappingRead,
)


class CreateTenantProductSeatMappingRequest(TenantProductSeatMappingCreate):
    pass


class CreateTenantProductSeatMappingResponse(TenantProductSeatMappingRead):
    pass
