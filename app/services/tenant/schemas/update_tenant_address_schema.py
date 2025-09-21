from app.services.tenant.schemas.tenant_address_schema import (
    TenantAddressRead,
    TenantAddressUpdate,
)


class UpdateTenantAddressRequest(TenantAddressUpdate):
    pass


class UpdateTenantAddressResponse(TenantAddressRead):
    pass
