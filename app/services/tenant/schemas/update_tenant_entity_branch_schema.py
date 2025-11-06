from app.services.tenant.schemas.tenant_entity_branch import (
    TenantEntityBranchRead,
    TenantEntityBranchUpdate,
)
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import (
    OnboardTenantProductSeatMapping,
)


class UpdateTenantEntityBranchRequest(TenantEntityBranchUpdate):
    product_seats: list[OnboardTenantProductSeatMapping] | None = None


class UpdateTenantEntityBranchResponse(TenantEntityBranchRead):
    pass
