from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.services.tenant.commands.update_tenant_entity_branch import UpdateTenantEntityBranch
from app.services.tenant.schemas.update_tenant_entity_branch_schema import (
    UpdateTenantEntityBranchRequest,
    UpdateTenantEntityBranchResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.put("/update_tenant_entity_branch", response_model=UpdateTenantEntityBranchResponse)
async def update_tenant_entity_branch(
        request: Request,
        body: UpdateTenantEntityBranchRequest
):
    db_session: AsyncSession = request.state.db_session
    command = UpdateTenantEntityBranch(body, db_session)
    result = await command.execute()
    return result
