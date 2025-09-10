from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_entity_branch import (
    TenantEntityBranchCreate,
    TenantEntityBranchRead,
)


class CreateTenantEntityBranchRequest(TenantEntityBranchCreate):
    pass


class CreateTenantEntityBranchResponse(TenantEntityBranchRead):
    pass
