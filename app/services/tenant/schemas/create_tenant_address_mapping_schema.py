from app.services.tenant.schemas.tenant_address_mapping_schema import (
    TenantAddressMappingCreate,
    TenantAddressMappingRead,
)


class CreateTenantAddressMappingRequest(TenantAddressMappingCreate):
    pass


class CreateTenantAddressMappingResponse(TenantAddressMappingRead):
    pass
