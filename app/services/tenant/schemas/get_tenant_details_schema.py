from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_entity import TenantEntityWithBranches
from app.services.tenant.schemas.tenant_schema import TenantRead


class GetTenantDetailsRequest(BaseSchema):
    id: int | None | None
    include_entities: bool = False
    include_branches: bool = False
    include_product_seats: bool = False
    include_product_seat_counts: bool = False
    include_functional_mapping_counts: bool = False


class TenantDetailsWithEntities(TenantRead):
        tenant_entities: list[TenantEntityWithBranches] = []

class GetTenantDetailsResponse(BaseSchema):
    tenant: TenantDetailsWithEntities
