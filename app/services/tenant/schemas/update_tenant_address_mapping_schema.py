from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_address_mapping_schema import (
    TenantAddressMappingUpdate,
    TenantAddressMappingRead,
)


class UpdateTenantAddressMappingRequest(TenantAddressMappingUpdate):
    pass


class UpdateTenantAddressMappingResponse(TenantAddressMappingRead):
    pass
