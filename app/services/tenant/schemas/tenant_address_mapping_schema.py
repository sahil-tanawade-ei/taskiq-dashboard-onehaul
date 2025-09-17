from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_address_schema import TenantAddressReadSummary


class BaseTenantAddressMapping(BaseSchema):
    tenant_id: int
    tenant_entity_id: int | None = None
    branch_id: int | None = None
    address_id: int
    address_type: str
    is_primary: bool = False


class TenantAddressMappingCreate(BaseTenantAddressMapping):
    pass


class TenantAddressMappingRead(BaseTenantAddressMapping):
    id: int
    address: TenantAddressReadSummary | None = None


class TenantAddressMappingUpdate(BaseSchema):
    id: int
    tenant_id: int | None = None
    tenant_entity_id: int | None = None
    branch_id: int | None = None
    address_id: int | None = None
    address_type: str | None = None
    is_primary: bool | None = None


class TenantAddressMappingReadSummary(BaseSchema):
    id: int
    tenant_id: int
    tenant_entity_id: int | None = None
    branch_id: int | None = None
    address_id: int
    address_type: str
    is_primary: bool
