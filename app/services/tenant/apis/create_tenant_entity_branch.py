from starlette.requests import Request

from app.services.tenant.commands.create_tenant_entity_branch import CreateTenantEntityBranch
from app.services.tenant.schemas.create_tenant_entity_branch_schema import (
    CreateTenantEntityBranchRequest,
    CreateTenantEntityBranchResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()

@router.post("/create_tenant_entity_branch", response_model=CreateTenantEntityBranchResponse)
async def create_tenant_entity_branch(
    request: Request,
    request_dto: CreateTenantEntityBranchRequest
):
    db_session = request.state.db_session

    tenant_id = request.state.current_tenant_user['tenant_id']
    request_dto.tenant_id = tenant_id

    command = CreateTenantEntityBranch(request_dto, db_session)
    result = await command.run()
    return result

