from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_address_schema import (
    TenantAddressUpdate,
    TenantAddressRead,
)


class UpdateTenantAddressRequest(TenantAddressUpdate):
    pass


class UpdateTenantAddressResponse(TenantAddressRead):
    pass
