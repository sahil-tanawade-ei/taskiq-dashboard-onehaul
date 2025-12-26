from starlette.requests import Request

from app.db.transaction import transaction
from app.services.tenant.commands.assign_tenant_user_roles import AssignTenantUserRoles
from app.services.tenant.schemas.assign_tenant_user_roles import (
    AssignTenantUserRolesRequest,
    AssignTenantUserRolesResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.post("/assign_tenant_user_roles", response_model=AssignTenantUserRolesResponse)
async def assign_tenant_user_roles(request: Request, request_dto: AssignTenantUserRolesRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = AssignTenantUserRoles(request_dto=request_dto, db_session=db_session)
        return await command.run()
