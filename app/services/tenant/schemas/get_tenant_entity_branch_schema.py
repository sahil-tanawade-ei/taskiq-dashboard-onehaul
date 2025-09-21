from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_address_mapping_schema import (
    TenantAddressMappingReadSummary,
)
from app.services.tenant.schemas.tenant_entity_branch import TenantEntityBranchRead
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import (
    TenantProductSeatMappingReadSummary,
)


class GetTenantEntityBranchRequest(BaseSchema):
    id: int
    include_product_seats: bool = False
    include_address: bool = False

class GetTenantEntityBranchResponse(BaseSchema):
    branch: TenantEntityBranchRead
    product_seat_mappings: list[TenantProductSeatMappingReadSummary] = []
    address_mappings: list[TenantAddressMappingReadSummary] = []

