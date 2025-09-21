from app.services.tenant.schemas.tenant_entity_branch import (
    TenantEntityBranchCreate,
    TenantEntityBranchRead,
)
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import (
    OnboardTenantProductSeatMapping,
)
from app.services.tenant.schemas.tenant_product_units_schema import OnboardTenantProductUnits


class CreateTenantEntityBranchRequest(TenantEntityBranchCreate):
    product_seats: list[OnboardTenantProductSeatMapping] | None = None
    product_units: list[OnboardTenantProductUnits] | None = None


class CreateTenantEntityBranchResponse(TenantEntityBranchRead):
    pass
