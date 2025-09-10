from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_entity_branch import (
    TenantEntityBranchUpdate,
    TenantEntityBranchRead,
)


class UpdateTenantEntityBranchRequest(TenantEntityBranchUpdate):
    pass


class UpdateTenantEntityBranchResponse(TenantEntityBranchRead):
    pass
