from app.services.tenant.schemas.tenant_entity_branch import (
    TenantEntityBranchRead,
    TenantEntityBranchUpdate,
)


class UpdateTenantEntityBranchRequest(TenantEntityBranchUpdate):
    pass


class UpdateTenantEntityBranchResponse(TenantEntityBranchRead):
    pass
