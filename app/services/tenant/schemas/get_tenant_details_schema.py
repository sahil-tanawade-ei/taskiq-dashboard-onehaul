from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_entity_branch import TenantEntityBranchReadSummary
from app.services.tenant.schemas.tenant_entity import TenantEntityRead
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import TenantProductSeatMappingReadSummary
from app.services.tenant.schemas.tenant_address_mapping_schema import TenantAddressMappingReadSummary


class GetTenantDetailsRequest(BaseSchema):
    id: int
    include_entities: bool = False
    include_branches: bool = False
    include_product_seats: bool = False
    include_address: bool = False


class TenantEntityWithDetails(TenantEntityRead):
    branches: list[TenantEntityBranchReadSummary] = []
    product_seat_mappings: list[TenantProductSeatMappingReadSummary] = []


class GetTenantDetailsResponse(BaseSchema):
    id: int
    tenant_name: str
    domain: str
    subdomain: str
    logo_url: str | None = None
    state: str
    entities: list[TenantEntityWithDetails] = []
    address_mappings: list[TenantAddressMappingReadSummary] = []
