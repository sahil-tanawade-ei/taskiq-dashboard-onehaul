from starlette.requests import Request

from app.services.tenant.commands.list_tenant_entity_branches import ListTenantEntityBranches
from app.services.tenant.schemas.list_tenant_entity_branches_schema import (
    ListTenantEntityBranchesResponse,
    ListTenantEntityBranchesRequest,
    AllowedFilterFields
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.post("/list_tenant_entity_branches", response_model=ListTenantEntityBranchesResponse)
async def list_tenant_entity_branches(request: Request, request_dto: ListTenantEntityBranchesRequest):

    db_session = request.state.db_session
    tenant_id = request.state.current_tenant.id

    request_dto.filters.tenant_id = tenant_id

    return await ListTenantEntityBranches(request_dto, db_session).execute()
