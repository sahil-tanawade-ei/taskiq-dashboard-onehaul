from app.services.tenant.schemas.tenant_product_seat_mapping_schema import (
    TenantProductSeatMappingUpdate,
    TenantProductSeatMappingRead,
)


class UpdateTenantProductSeatMappingRequest(TenantProductSeatMappingUpdate):
    pass


class UpdateTenantProductSeatMappingResponse(TenantProductSeatMappingRead):
    pass
