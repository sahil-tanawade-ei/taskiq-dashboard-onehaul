from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_address_schema import (
    TenantAddressCreate,
    TenantAddressRead,
)


class CreateTenantAddressRequest(TenantAddressCreate):
    pass


class CreateTenantAddressResponse(TenantAddressRead):
    pass
