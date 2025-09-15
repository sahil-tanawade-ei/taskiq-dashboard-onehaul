from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_entity_branch import (
    TenantEntityBranchCreate,
    TenantEntityBranchRead,
)
from app.services.tenant.schemas.tenant_product_seat_mapping_schema import OnboardTenantProductSeatMapping


class CreateTenantEntityBranchRequest(TenantEntityBranchCreate):
    product_seats: list[OnboardTenantProductSeatMapping] | None = None


class CreateTenantEntityBranchResponse(TenantEntityBranchRead):
    pass
