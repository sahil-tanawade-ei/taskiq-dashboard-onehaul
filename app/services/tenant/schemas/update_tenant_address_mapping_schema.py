from app.services.tenant.schemas.tenant_address_mapping_schema import (
    TenantAddressMappingRead,
    TenantAddressMappingUpdate,
)


class UpdateTenantAddressMappingRequest(TenantAddressMappingUpdate):
    pass


class UpdateTenantAddressMappingResponse(TenantAddressMappingRead):
    pass
